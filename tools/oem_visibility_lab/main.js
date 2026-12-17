'use strict';
// A disposable, foreground-only OAP app. No vehicle, network or filesystem calls.
const OnlineApp = require('oap-sdk/src/core/OnlineApp.js');
class VisibilityLab extends OnlineApp {
    constructor() {
        super();
        this.ready = false;
        this.own = new Set();
        this.on('error', () => {});
        this.on('initialized', () => this.prepare().catch(e => console.error('M_OEM Lab init: '+e.message)));
        this.on('entryPointExecute', uuid => {
            if (this.ready) this.open(uuid).catch(e => console.error('M_OEM Lab open: '+e.message));
        });
        this.on('changeVisibility', data => {
            if (data && data.visible === false) {
                Promise.resolve(this.unregisterHmiVisible()).catch(()=>{});
                Promise.resolve(this.registerInactive()).catch(()=>{});
            }
        });
        this.on('shutdown', () => {
            Promise.resolve().then(()=>this.destroyBundles()).catch(()=>{}).then(()=>process.exit(0));
        });
    }
    async prepare() {
        if (!this.rhmiApplication) { await this.initialized(); return; }
        const state = this.rhmiApplication.getByName('M_OEM_Lab_State');
        if (!state) throw new Error('test state unavailable');
        const declared = this.appDescription.application.entryPoints;
        // Treat both test entries identically if the manager supplies them.
        for (const ep of this.getEntryPoints()) {
            const uuid = ep.getDescription().uuid;
            if (!declared.some(d=>d.uuid===uuid)) continue;
            try {
                await ep.init();
                await this.rhmiApplication.mapEntryState(uuid,state);
                await ep.setAvailability('ENABLED');
                this.own.add(uuid);
            } catch (e) { console.error('M_OEM Lab entry: '+e.message); }
        }
        await this.initialized();
        this.ready = true;
        const uuid = this.getLastExecutedEntryPointUuid && this.getLastExecutedEntryPointUuid();
        if (uuid && this.own.has(uuid)) await this.open(uuid);
    }
    async open(uuid) {
        if (!this.own.has(uuid)) return;
        await this.rhmiApplication.openEntryState(uuid);
        await this.registerActive();
        await this.registerHmiVisible();
    }
}
const app = new VisibilityLab();
app.start().catch(e=>console.error('M_OEM Lab start: '+e.message));
