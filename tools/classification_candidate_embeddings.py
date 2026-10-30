"""Pinned local embeddings and fail-closed caches for candidate retrieval.

Only :func:`prepare_model` with ``online_download=True`` can access the network.
The encoder reads two verified local files; it does not use Hub inference APIs.
"""
from __future__ import annotations

import hashlib
import io
import json
import os
from pathlib import Path
import tempfile
from urllib.request import urlopen


MODEL = {
    "id": "intfloat/multilingual-e5-small",
    "revision": "614241f622f53c4eeff9890bdc4f31cfecc418b3",
    "license": "MIT",
    "dimensions": 384,
    "files": {
        "model.onnx": {
            "source": "onnx/model_qint8_avx512_vnni.onnx",
            "size": 118346824,
            "sha256": "dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88",
        },
        "tokenizer.json": {
            "source": "tokenizer.json",
            "size": 17082730,
            "sha256": "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
        },
    },
    "preprocessing": {
        "version": 1,
        "prefixes": {"query": "query: ", "document": "passage: "},
        "window_body_tokens": 480,
        "window_overlap_tokens": 64,
        "special_tokens": ["<s>", "</s>"],
        "pooling": "attention-mask mean, L2; window mean, L2",
        "dtype": "float32",
        "truncation": False,
    },
}
CACHE_VERSION = 1
PREPARE_HINT = "Run python -B -m tools.classification_candidates prepare-model --download (see the CLI guide)."


class CandidateEmbeddingError(ValueError):
    """A model or cache cannot safely be used for the requested search."""


def _json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False,
                       separators=(",", ":")) + "\n").encode("utf-8")


def _file_hash(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _atomic_write(path, payload):
    """Replace one completed file; a failed cache pair is rejected by its hash."""
    path = Path(path)
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as handle:
            temporary = Path(handle.name)
            handle.write(payload)
        os.replace(temporary, path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)


def _valid_artifact(path, expected):
    return (path.is_file() and path.stat().st_size == expected["size"]
            and _file_hash(path) == expected["sha256"])


def prepare_model(model_dir, *, online_download=False):
    """Verify local artifacts, optionally download only the two pinned files.

    Downloads contain public model data only. A failed download never replaces
    an existing artifact; length and SHA256 must match before the atomic rename.
    No remote Python code is loaded or executed.
    """
    model_dir = Path(model_dir)
    for name, expected in MODEL["files"].items():
        destination = model_dir / name
        if _valid_artifact(destination, expected):
            continue
        if not online_download:
            raise CandidateEmbeddingError(f"Missing or corrupt model file: {destination}. {PREPARE_HINT}")
        model_dir.mkdir(parents=True, exist_ok=True)
        url = (f"https://huggingface.co/{MODEL['id']}/resolve/"
               f"{MODEL['revision']}/{expected['source']}")
        temporary = None
        try:
            digest = hashlib.sha256()
            size = 0
            with urlopen(url, timeout=60) as response:
                with tempfile.NamedTemporaryFile(dir=model_dir, delete=False) as handle:
                    temporary = Path(handle.name)
                    for chunk in iter(lambda: response.read(1024 * 1024), b""):
                        size += len(chunk)
                        if size > expected["size"]:
                            raise CandidateEmbeddingError(f"Download larger than pinned artifact: {name}")
                        digest.update(chunk)
                        handle.write(chunk)
            if size != expected["size"] or digest.hexdigest() != expected["sha256"]:
                raise CandidateEmbeddingError(f"Downloaded model checksum or size differs: {name}")
            os.replace(temporary, destination)
        except OSError as exc:
            raise CandidateEmbeddingError(f"Model preparation failed for {name}: {exc}") from exc
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)
    return json.loads(_json_bytes(MODEL))


def _numpy():
    try:
        import numpy
    except ImportError as exc:
        raise CandidateEmbeddingError(
            "Optional embedding dependencies missing. Install requirements-classification-candidates.txt."
        ) from exc
    return numpy


def _normalise(vectors):
    np = _numpy()
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    if not np.isfinite(vectors).all() or (norms <= 0).any():
        raise CandidateEmbeddingError("Encoder produced non-finite or zero embeddings.")
    return (vectors / norms).astype(np.float32)


class Encoder:
    """Encode complete texts locally with E5's query/document prefixes.

    Long inputs use deterministic overlapping token windows, each with its own
    prefix and special tokens. Their normalised vectors are averaged and again
    normalised. This is retrieval preprocessing, not a split of canonical facts.
    """

    def __init__(self, model_dir, *, threads=2, batch_size=8):
        if threads < 1 or batch_size < 1:
            raise CandidateEmbeddingError("threads and batch_size must be positive integers.")
        model = prepare_model(model_dir)
        np = _numpy()
        try:
            import onnxruntime as ort
            import tokenizers
        except ImportError as exc:
            raise CandidateEmbeddingError(
                "Optional embedding dependencies missing. Install requirements-classification-candidates.txt."
            ) from exc
        self.batch_size = batch_size
        options = ort.SessionOptions()
        options.intra_op_num_threads = threads
        options.inter_op_num_threads = 1
        try:
            self.tokenizer = tokenizers.Tokenizer.from_file(str(Path(model_dir) / "tokenizer.json"))
            self.tokenizer.no_padding()
            self.tokenizer.no_truncation()
            self.session = ort.InferenceSession(
                str(Path(model_dir) / "model.onnx"), sess_options=options,
                providers=["CPUExecutionProvider"],
            )
        except Exception as exc:
            raise CandidateEmbeddingError(f"Cannot load verified local model: {exc}") from exc
        self.metadata = {
            "model": model,
            "runtime": {"onnxruntime": ort.__version__, "tokenizers": tokenizers.__version__,
                        "numpy": np.__version__, "provider": "CPUExecutionProvider",
                        "threads": threads, "batch_size": batch_size},
            "dimensions": MODEL["dimensions"], "dtype": "float32",
        }

    def _windows(self, text, role):
        """Return complete body-token windows, never silently truncate input."""
        # Metaspace adds the word boundary to the body. Encoding a trailing
        # prefix space separately would add an extra token absent in E5 input.
        prefix = self.tokenizer.encode(MODEL["preprocessing"]["prefixes"][role].rstrip(),
                                       add_special_tokens=False).ids
        body = self.tokenizer.encode(text, add_special_tokens=False).ids
        width = MODEL["preprocessing"]["window_body_tokens"]
        stride = width - MODEL["preprocessing"]["window_overlap_tokens"]
        # The pinned tokenizer uses <s> A </s> and token type 0 throughout.
        first = self.tokenizer.token_to_id("<s>")
        last = self.tokenizer.token_to_id("</s>")
        for start in range(0, max(1, len(body)), stride):
            yield [first] + prefix + body[start:start + width] + [last]
            if start + width >= len(body):
                break

    def encode(self, texts, role="query"):
        """Return a finite, L2-normalised float32 matrix in input order."""
        np = _numpy()
        if role not in MODEL["preprocessing"]["prefixes"]:
            raise CandidateEmbeddingError("Embedding role must be query or document.")
        texts = list(texts)
        if any(not isinstance(text, str) or not text.strip() for text in texts):
            raise CandidateEmbeddingError("Embedding texts must be non-empty strings.")
        totals = np.zeros((len(texts), MODEL["dimensions"]), dtype=np.float32)
        counts = np.zeros(len(texts), dtype=np.int64)
        windows = [(index, ids) for index, text in enumerate(texts)
                   for ids in self._windows(text, role)]
        for start in range(0, len(windows), self.batch_size):
            batch = windows[start:start + self.batch_size]
            length = max(len(ids) for _, ids in batch)
            inputs = np.full((len(batch), length), self.tokenizer.token_to_id("<pad>"), dtype=np.int64)
            mask = np.zeros_like(inputs)
            for row, (_, ids) in enumerate(batch):
                inputs[row, :len(ids)] = ids
                mask[row, :len(ids)] = 1
            try:
                hidden = self.session.run(["last_hidden_state"], {
                    "input_ids": inputs, "attention_mask": mask, "token_type_ids": np.zeros_like(inputs),
                })[0]
            except Exception as exc:
                raise CandidateEmbeddingError(f"Local ONNX inference failed: {exc}") from exc
            weights = mask[..., None].astype(np.float32)
            vectors = _normalise((hidden * weights).sum(axis=1) / weights.sum(axis=1))
            for (index, _), vector in zip(batch, vectors):
                totals[index] += vector
                counts[index] += 1
        if not texts:
            return totals
        return _normalise(totals / counts[:, None].astype(np.float32))


def _cache_identity(classes, encoder):
    """Bind row order, identity, complete class content and encoder processing."""
    rows = []
    seen = set()
    for record in classes:
        key = (record["scheme"], record["class_id"])
        if key in seen:
            raise CandidateEmbeddingError(f"Duplicate class identity in cache: {key}")
        seen.add(key)
        rows.append({"scheme": key[0], "class_id": key[1],
                     "text_sha256": hashlib.sha256(record["search_text"].encode("utf-8")).hexdigest(),
                     "content_sha256": hashlib.sha256(_json_bytes(record)).hexdigest()})
    return {"cache_version": CACHE_VERSION, "encoder": encoder.metadata, "rows": rows}


def _validate_vectors(vectors, count, dimensions):
    np = _numpy()
    if vectors.dtype != np.float32 or vectors.shape != (count, dimensions) or dimensions < 1:
        raise CandidateEmbeddingError("Cache embedding shape/dtype does not match its identity.")
    norms = np.linalg.norm(vectors, axis=1)
    if not np.isfinite(vectors).all() or not np.allclose(norms, 1.0, rtol=1e-4, atol=1e-5):
        raise CandidateEmbeddingError("Cache contains non-finite, zero or non-normalised vectors.")


def write_cache(cache_dir, classes, encoder):
    """Explicitly build the local class-vector cache; return vectors in row order."""
    np = _numpy()
    identity = _cache_identity(classes, encoder)
    vectors = encoder.encode([row["search_text"] for row in classes], role="document")
    _validate_vectors(vectors, len(classes), encoder.metadata["dimensions"])
    payload = io.BytesIO()
    np.save(payload, vectors, allow_pickle=False)
    binary = payload.getvalue()
    manifest = {"identity": identity, "vectors_sha256": hashlib.sha256(binary).hexdigest()}
    cache_dir = Path(cache_dir)
    cache_dir.mkdir(parents=True, exist_ok=True)
    _atomic_write(cache_dir / "vectors.npy", binary)
    _atomic_write(cache_dir / "manifest.json", _json_bytes(manifest))
    return vectors


def load_cache(cache_dir, classes, encoder):
    """Read a verified cache or raise; never rebuild or contact the network."""
    np = _numpy()
    cache_dir = Path(cache_dir)
    try:
        manifest = json.loads((cache_dir / "manifest.json").read_text(encoding="utf-8"))
        if manifest["identity"] != _cache_identity(classes, encoder):
            raise CandidateEmbeddingError("Stale/incompatible cache; run the explicit prepare command again.")
        binary = (cache_dir / "vectors.npy").read_bytes()
        if hashlib.sha256(binary).hexdigest() != manifest["vectors_sha256"]:
            raise CandidateEmbeddingError("Cache vector checksum differs; prepare the cache again.")
        vectors = np.load(io.BytesIO(binary), allow_pickle=False)
        _validate_vectors(vectors, len(classes), encoder.metadata["dimensions"])
    except CandidateEmbeddingError:
        raise
    except (OSError, ValueError, KeyError, TypeError, EOFError) as exc:
        raise CandidateEmbeddingError(f"Missing or corrupt cache; run explicit preparation: {exc}") from exc
    return vectors
