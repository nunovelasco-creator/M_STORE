'use strict';
// Node 8 compatible. Never exit the process ourselves; only MainApp may do that.
module.exports = function createForegroundLifecycle(app, log, clock) {
    const defer = clock ? clock.set : setTimeout;
    const cancel = clock ? clock.clear : clearTimeout;
    let visible = false, seen = false, stopped = false, timer = null, serial = Promise.resolve();
    const invoke = name => {
        if (typeof app[name] !== 'function') throw new Error('SDK method unavailable: ' + name);
        return app[name]();
    };
    const enqueue = task => {
        serial = serial.then(task).catch(e => log.warn('foreground-only: ' + (e && e.message || e)));
        return serial;
    };
    function clear() { if (timer !== null) { cancel(timer); timer = null; } }
    function change(next) {
        next = !!next;
        if (stopped || (next === visible && seen)) return;
        visible = next;
        clear();
        if (next) {
            seen = true;
            enqueue(() => visible && !stopped ? Promise.resolve().then(() => invoke('registerActive')).then(() => {
                if (visible && !stopped) return invoke('registerHmiVisible');
            }) : null);
        } else if (seen) {
            // Let internal HMI state transitions settle; only a genuine app-stack exit retires it.
            timer = defer(() => {
                timer = null;
                if (visible || stopped) return;
                enqueue(() => {
                    if (visible || stopped) return;
                    return Promise.resolve().then(() => invoke('unregisterHmiVisible')).catch(e => {
                        log.warn('foreground-only visibility: ' + (e && e.message || e));
                    }).then(() => {
                        if (visible || stopped) return;
                        return Promise.resolve().then(() => invoke('registerInactive')).then(() => {
                            log.info('foreground-only: inactive reported; waiting for MainApp shutdown');
                        });
                    });
                });
            }, 350);
        }
    }
    function close() { stopped = true; clear(); }
    return { change, close, settled: () => serial };
};
