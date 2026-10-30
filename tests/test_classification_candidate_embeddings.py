"""Failure boundaries for local models and caches; doubles do not test quality."""
import copy
import hashlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import classification_candidate_embeddings as embeddings

try:
    import numpy as np
except ImportError:
    np = None


def classes():
    return [
        {"scheme": "jrc", "class_id": "jrc:one", "search_text": "Vollständiger Text ä",
         "source": {"version": "2024"}},
        {"scheme": "capri", "class_id": "capri:one", "search_text": "Another complete text"},
    ]


class FixedEncoder:
    def __init__(self):
        self.metadata = {"model": {"revision": "fixed", "preprocessing": "test"},
                         "dimensions": 2, "dtype": "float32"}
        self.roles = []

    def encode(self, texts, role="query"):
        self.roles.append(role)
        return np.tile(np.array([[0.6, 0.8]], dtype=np.float32), (len(texts), 1))


class ModelPreparationTests(unittest.TestCase):
    def test_missing_model_fails_without_network_or_optional_imports(self):
        with tempfile.TemporaryDirectory() as directory:
            with patch.object(embeddings, "urlopen") as network:
                with patch.object(embeddings, "_numpy") as dependencies:
                    with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "prepare-model --download"):
                        embeddings.Encoder(directory)
            network.assert_not_called()
            dependencies.assert_not_called()

    def test_corrupt_model_fails_offline(self):
        with tempfile.TemporaryDirectory() as directory:
            (Path(directory) / "model.onnx").write_bytes(b"not a model")
            with patch.object(embeddings, "urlopen") as network:
                with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "corrupt model"):
                    embeddings.prepare_model(directory)
            network.assert_not_called()

    def test_explicit_prepare_verifies_download_before_replacement(self):
        payload = b"small test artifact"
        files = {"model.onnx": {"source": "onnx/model.onnx", "size": len(payload),
                                "sha256": hashlib.sha256(payload).hexdigest()}}
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "model.onnx"
            target.write_bytes(b"preserve previous bytes")
            with patch.dict(embeddings.MODEL, {"files": files}):
                with patch.object(embeddings, "urlopen", return_value=io.BytesIO(b"wrong")):
                    with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "checksum or size"):
                        embeddings.prepare_model(directory, online_download=True)
                self.assertEqual(target.read_bytes(), b"preserve previous bytes")
                self.assertEqual([target], list(Path(directory).iterdir()))
                with patch.object(embeddings, "urlopen", return_value=io.BytesIO(payload)) as network:
                    result = embeddings.prepare_model(directory, online_download=True)
                self.assertIn(embeddings.MODEL["revision"], network.call_args.args[0])
                self.assertEqual(target.read_bytes(), payload)
                self.assertEqual(result["files"], files)
                with patch.object(embeddings, "urlopen") as network:
                    embeddings.prepare_model(directory)
                network.assert_not_called()


@unittest.skipIf(np is None, "optional numpy is not installed")
class CacheTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        self.encoder = FixedEncoder()
        self.classes = classes()

    def test_cache_roundtrip_uses_document_role_and_is_byte_reproducible(self):
        before = copy.deepcopy(self.classes)
        first = embeddings.write_cache(self.root, self.classes, self.encoder)
        files = {path.name: path.read_bytes() for path in self.root.iterdir()}
        self.assertEqual(self.encoder.roles, ["document"])
        with patch.object(embeddings, "urlopen") as network:
            second = embeddings.load_cache(self.root, self.classes, self.encoder)
        network.assert_not_called()
        np.testing.assert_array_equal(first, second)
        embeddings.write_cache(self.root, self.classes, self.encoder)
        self.assertEqual(files, {path.name: path.read_bytes() for path in self.root.iterdir()})
        self.assertEqual(before, self.classes)

    def test_missing_cache_has_actionable_error_and_never_encodes(self):
        with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "explicit preparation"):
            embeddings.load_cache(self.root, self.classes, self.encoder)
        self.assertEqual(self.encoder.roles, [])

    def test_identity_order_definition_version_and_preprocessing_invalidate_cache(self):
        embeddings.write_cache(self.root, self.classes, self.encoder)
        changes = []
        reordered = list(reversed(self.classes))
        changes.append((reordered, FixedEncoder()))
        for path, value in [("scheme", "other"), ("class_id", "jrc:changed"),
                            ("search_text", "Changed definition"), ("source", {"version": "2025"})]:
            updated = copy.deepcopy(self.classes)
            updated[0][path] = value
            changes.append((updated, FixedEncoder()))
        for field in ("revision", "preprocessing"):
            updated_encoder = FixedEncoder()
            updated_encoder.metadata["model"][field] = "different"
            changes.append((self.classes, updated_encoder))
        for changed_classes, changed_encoder in changes:
            with self.subTest(classes=changed_classes, encoder=changed_encoder.metadata):
                with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "Stale/incompatible"):
                    embeddings.load_cache(self.root, changed_classes, changed_encoder)

    def test_same_code_in_different_systems_is_allowed_but_exact_duplicates_fail(self):
        embeddings.write_cache(self.root, self.classes, self.encoder)
        with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "Duplicate class"):
            embeddings.write_cache(self.root, self.classes + [self.classes[0]], self.encoder)

    def test_corrupt_cache_hash_is_rejected(self):
        embeddings.write_cache(self.root, self.classes, self.encoder)
        with (self.root / "vectors.npy").open("ab") as handle:
            handle.write(b"changed")
        with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "checksum"):
            embeddings.load_cache(self.root, self.classes, self.encoder)

    def test_nan_zero_wrong_dimensions_and_dtype_are_rejected(self):
        variants = [np.array([[float("nan"), 1], [0, 1]], dtype=np.float32),
                    np.zeros((2, 2), dtype=np.float32), np.ones((2, 3), dtype=np.float32),
                    np.ones((2, 2), dtype=np.float64), np.zeros((2, 0), dtype=np.float32)]
        for vectors in variants:
            with self.subTest(shape=vectors.shape, dtype=vectors.dtype):
                with patch.object(self.encoder, "encode", return_value=vectors):
                    with self.assertRaises(embeddings.CandidateEmbeddingError):
                        embeddings.write_cache(self.root, self.classes, self.encoder)

    def test_valid_hash_does_not_bypass_vector_checks(self):
        embeddings.write_cache(self.root, self.classes, self.encoder)
        payload = io.BytesIO()
        np.save(payload, np.zeros((2, 2), dtype=np.float32), allow_pickle=False)
        binary = payload.getvalue()
        manifest_path = self.root / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        manifest["vectors_sha256"] = hashlib.sha256(binary).hexdigest()
        manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        (self.root / "vectors.npy").write_bytes(binary)
        with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "zero or non-normalised"):
            embeddings.load_cache(self.root, self.classes, self.encoder)


@unittest.skipIf(np is None, "optional numpy is not installed")
class EncoderBoundaryTests(unittest.TestCase):
    def encoder(self, session):
        encoder = embeddings.Encoder.__new__(embeddings.Encoder)
        encoder.tokenizer = WordTokenizer()
        encoder.batch_size = 2
        encoder.session = session
        return encoder

    def test_missing_optional_runtime_has_installation_hint(self):
        with patch.object(embeddings, "prepare_model", return_value=embeddings.MODEL):
            with patch.dict(sys.modules, {"onnxruntime": None}):
                with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "requirements-classification"):
                    embeddings.Encoder("unused-test-model")

    def test_empty_batch_is_valid_but_empty_text_or_wrong_role_is_not(self):
        encoder = self.encoder(None)
        self.assertEqual(encoder.encode([]).shape, (0, 384))
        for texts, role in [([" "], "query"), (["100"], "passage"), ([None], "query")]:
            with self.assertRaises(embeddings.CandidateEmbeddingError):
                encoder.encode(texts, role=role)

    def test_inference_errors_remain_actionable_errors(self):
        class BrokenSession:
            def run(self, names, inputs):
                raise RuntimeError("unsupported instruction")
        with self.assertRaisesRegex(embeddings.CandidateEmbeddingError, "ONNX inference failed"):
            self.encoder(BrokenSession()).encode(["100 101"])

    def test_padding_is_masked_and_regular_encoding_never_accesses_network(self):
        class Session:
            def run(self, names, inputs):
                shape = (*inputs["input_ids"].shape, 384)
                values = np.ones(shape, dtype=np.float32)
                values[:, :, 0] = inputs["input_ids"]
                return [values]
        encoder = self.encoder(Session())
        alone = encoder.encode(["100 101"])
        with patch.object(embeddings, "urlopen") as network:
            together = encoder.encode(["100 101", "200 201 202 203 204 205"])
            repeated = encoder.encode(["100 101", "200 201 202 203 204 205"])
        network.assert_not_called()
        np.testing.assert_array_equal(alone[0], together[0])
        np.testing.assert_array_equal(together, repeated)
        np.testing.assert_allclose(np.linalg.norm(together, axis=1), 1, atol=1e-6)


class WordTokenizer:
    """Integer tokens make source coverage inspectable without a model download."""
    def encode(self, text, add_special_tokens=False):
        class Encoding:
            ids = []
        result = Encoding()
        result.ids = [8 if text.startswith("query") else 9] if ":" in text else list(map(int, text.split()))
        if text.endswith(" "):
            result.ids.append(99)  # Separate trailing space must not duplicate the body boundary.
        return result

    def token_to_id(self, token):
        return {"<s>": 0, "</s>": 2, "<pad>": 1}[token]


class WindowTests(unittest.TestCase):
    def test_every_body_token_is_retained_and_every_window_has_the_role_prefix(self):
        encoder = embeddings.Encoder.__new__(embeddings.Encoder)
        encoder.tokenizer = WordTokenizer()
        body = list(range(100, 1400))
        text = " ".join(map(str, body))
        for role, prefix in [("query", 8), ("document", 9)]:
            windows = list(encoder._windows(text, role))
            self.assertEqual(len(windows), 3)
            for window, start in zip(windows, (0, 416, 832)):
                self.assertEqual(window[:2], [0, prefix])
                self.assertEqual(window[-1], 2)
                self.assertEqual(window[2:-1], body[start:start + 480])
                self.assertLessEqual(len(window), 512)
            self.assertEqual(set(body), {token for window in windows for token in window[2:-1]})


if __name__ == "__main__":
    unittest.main()
