/** A disposable Worker keeps SQLite builds and exploratory queries off the UI thread. */
export function createQueryClient({onStatus = () => {}, workerFactory, timeoutMs = 8000} = {}) {
  let worker = null, sequence = 0, initialization = null, disposed = false;
  const pending = new Map();
  function end(error) {
    worker?.terminate(); worker = null; initialization = null;
    for (const item of pending.values()) { clearTimeout(item.timer); item.reject(error); }
    pending.clear();
  }
  function ensureWorker() {
    if (disposed) throw new Error('Das Abfragelabor wurde geschlossen.');
    if (worker) return worker;
    worker = workerFactory ? workerFactory() : new Worker(new URL('./query-worker.js', import.meta.url));
    worker.onmessage = ({data}) => {
      if (data.type === 'status') { onStatus(data.status); return; }
      const item = pending.get(data.id); if (!item) return;
      clearTimeout(item.timer); pending.delete(data.id);
      if (data.type === 'error') item.reject(Object.assign(new Error(data.message), {code:data.code || 'QUERY_ERROR'}));
      else item.resolve(data.result);
    };
    worker.onerror = () => end(new Error('Die lokale SQLite-Laufzeit konnte nicht geladen werden. Bitte die mit dem Patch bereitgestellten sql.js-Dateien prüfen und erneut versuchen.'));
    return worker;
  }
  function request(type, payload, budget) {
    const target = ensureWorker(), id = ++sequence;
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => {
        const error = Object.assign(new Error(type === 'init' ? 'Der Datenbankaufbau dauert zu lange. Bitte erneut versuchen.' : 'Die Abfrage wurde nach 8 Sekunden gestoppt. Bitte enger eingrenzen oder LIMIT verwenden.'), {code:'QUERY_TIMEOUT'});
        end(error); onStatus({stage:'stopped',message:error.message});
      }, budget);
      pending.set(id, {resolve, reject, timer});
      target.postMessage({id, type, ...payload});
    });
  }
  function initialize() {
    if (!initialization) {
      const promise = request('init', {}, 60000);
      initialization = promise;
      promise.catch(() => { if (initialization === promise) initialization = null; });
    }
    return initialization;
  }
  return {
    initialize,
    async query(sql, params = [], options = {}) {
      await initialize();
      return request('query', {sql, params, options}, timeoutMs);
    },
    cancel() {
      const error = Object.assign(new Error('Abfrage abgebrochen.'), {name:'AbortError', code:'QUERY_CANCELLED'});
      end(error); onStatus({stage:'stopped',message:'Abfrage abgebrochen. Die nächste Abfrage kann direkt starten.'});
    },
    dispose() { disposed = true; end(Object.assign(new Error('Abfragelabor geschlossen.'), {name:'AbortError',code:'QUERY_CANCELLED'})); },
  };
}
