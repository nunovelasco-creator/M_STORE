'use strict';
// A disposable foreground-only OAP app. Only its own RHMI entry points are used.
const sdk = require('oap-sdk/src/core/OnlineApp.js');
const OnlineApp = typeof sdk === 'function' ? sdk : sdk.OnlineApp;
const START_REASONS = ['ENTRY_POINT','LUM','BOOKMARK','START_WIDGET','TRIGGER_HMI','SPEECH_COMMAND'];
const ENTRY_TIMEOUT = 2500;
function message(e) { return String(e && (e.message || e)); }
function bounded(fn, name) {
    let timer;
    return Promise.race([
        Promise.resolve().then(fn),
        new Promise((resolve,reject) => { timer = setTimeout(()=>reject(new Error(name+' timed out')),ENTRY_TIMEOUT); })
    ]).then(v => { clearTimeout(timer); return v; }, e => { clearTimeout(timer); throw e; });
}
class VisibilityLab extends OnlineApp {
    constructor() {
        super();
        this.ready = false;
        this.own = new Set();
        this.pending = null;
        this.preparation = null;
        this.opening = null;
        this.stopping = false;
        this.on('error', e => console.error('M_OEM SDK: '+message(e)));
        this.on('initialized', () => this.prepare().catch(e => console.error('M_OEM Lab init: '+message(e))));
        this.on('entryPointExecute', uuid => {
            if (!uuid || this.stopping) return;
            if (!this.ready) { this.pending = uuid; return; }
            this.open(uuid).catch(e => console.error('M_OEM Lab open: '+message(e)));
        });
        this.on('changeVisibility', data => {
            if (data && data.visible === false) {
                this.opening = null;
                if (this.ready) this.report(false);
            }
        });
        this.on('shutdown', () => {
            this.stopping = true;
            Promise.resolve().then(()=>this.destroyBundles()).catch(()=>{}).then(()=>process.exit(0));
        });
    }
    foreground() {
        const data = this.getVisibilityData && this.getVisibilityData();
        return START_REASONS.indexOf((data && data.reason) || this.startReason) >= 0;
    }
    prepare() {
        if (!this.preparation) this.preparation = this.setup();
        return this.preparation;
    }
    async setup() {
        if (!this.rhmiApplication) { await this.initialized(); return; }
        const rhmi = this.rhmiApplication;
        if (typeof rhmi.getById === 'function') {
            try { this.state = rhmi.getById('1'); } catch (e) { console.error('M_OEM state ID: '+message(e)); }
        }
        if (!this.state && typeof rhmi.getByName === 'function') this.state = rhmi.getByName('M_OEM_Lab_State');
        if (!this.state) throw new Error('test state unavailable');
        const declared = (this.appDescription && this.appDescription.application && this.appDescription.application.entryPoints) || [];
        const entries = this.getEntryPoints().filter(ep => declared.some(d=>d.uuid===ep.getDescription().uuid));
        if (!entries.length) console.error('M_OEM Lab: no own entry point handed over');
        // A missing/unresponsive private entry must not prevent the public entry from opening.
        await Promise.all(entries.map(async ep => {
            const uuid = ep.getDescription().uuid;
            try {
                await bounded(async () => {
                    await ep.init();
                    await rhmi.mapEntryState(uuid,this.state);
                    await ep.setAvailability('ENABLED');
                }, 'entry '+uuid);
                this.own.add(uuid);
            } catch (e) { console.error('M_OEM Lab entry: '+message(e)); }
        }));
        const foreground = this.foreground();
        const last = this.getLastExecutedEntryPointUuid && this.getLastExecutedEntryPointUuid();
        const requested = this.own.has(this.pending) ? this.pending : (foreground && this.own.has(last) ? last : null);
        const defaultEntry = declared.find(d=>d.private===false && this.own.has(d.uuid));
        const first = requested || (foreground && defaultEntry && defaultEntry.uuid);
        // Notify the manager of the foreground state before completing initialization.
        if (first) this.reportActive();
        await this.initialized();
        this.ready = true;
        const queued = this.pending;
        this.pending = null;
        const toOpen = (this.own.has(queued) && queued) || first;
        if (toOpen) await this.open(toOpen);
        console.log('M_OEM Lab initialized: '+this.own.size+' own entry point(s)');
    }
    reportActive() {
        try { Promise.resolve(this.registerActive()).catch(e=>console.error('M_OEM active: '+message(e))); }
        catch(e) { console.error('M_OEM active: '+message(e)); }
    }
    report(visible) {
        const actions = visible ? ['registerActive','registerHmiVisible'] : ['unregisterHmiVisible','registerInactive'];
        actions.forEach(name => Promise.resolve().then(()=>this[name]()).catch(e=>console.error('M_OEM status: '+message(e))));
    }
    open(uuid) {
        if (!this.ready || this.stopping || !this.own.has(uuid)) return Promise.resolve();
        const previous = this.opening;
        if (previous && previous.uuid===uuid && Date.now()-previous.at<1000) return previous.done;
        const done = Promise.resolve().then(()=>this.rhmiApplication.openEntryState(uuid)).catch(e => {
            if (this.stopping || !/INVALID_UUID/.test(message(e))) throw e;
            console.log('M_OEM Lab: entry refused, opening own RHMI state');
            return this.rhmiApplication.openState(this.state);
        }).then(()=>{ if (!this.stopping) this.report(true); });
        this.opening = {uuid,at:Date.now(),done};
        return done;
    }
}
const app = new VisibilityLab();
app.start().catch(e=>console.error('M_OEM Lab start: '+message(e)));
