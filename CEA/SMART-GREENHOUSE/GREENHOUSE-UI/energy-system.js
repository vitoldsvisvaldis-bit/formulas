// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
// ⚡ Energy Management System (L2 - Energy Buffer)
// Constraint layer for production system

class EnergyBudget {
    constructor(config) {
        this.gridLimit = config.gridLimit; // 11 kW
        this.maxPeakLoad = config.maxPeakLoad; // 8 kW
        this.baseLiveLoad = config.baseLiveLoad; // 3.5 kW (always on)
        this.gridPhases = config.gridPhases;
        this.gridVoltage = config.gridVoltage;
        this.circuitCapacity = config.circuitCapacity;
    }

    // L1 → L2 energy flow
    calculateAvailableBudget() {
        return this.gridLimit - this.baseLiveLoad;
    }

    // Can production system handle this peak load?
    canSupportPeakLoad(peakLoad) {
        return peakLoad <= this.maxPeakLoad;
    }

    // Total grid headroom
    getSafetyMargin() {
        return this.gridLimit - this.maxPeakLoad;
    }

    // Per-phase limit (3-phase system)
    getPhaseLimit() {
        return this.gridLimit / this.gridPhases;
    }

    // Display info
    getInfo() {
        return {
            gridLimit: this.gridLimit,
            available: this.calculateAvailableBudget(),
            maxPeak: this.maxPeakLoad,
            safetyMargin: this.getSafetyMargin(),
            perPhase: this.getPhaseLimit(),
            baseLoad: this.baseLiveLoad
        };
    }
}

class Battery {
    constructor(config) {
        this.id = config.id;
        this.name = config.name;
        this.capacity = config.capacity; // kWh
        this.voltage = config.voltage;
        this.chargeTime = config.chargeTime; // hours
        this.dischargeTime = config.dischargeTime; // hours
        this.peakOutput = config.peakOutput; // kW
        this.cost = config.cost;
        this.lifespan = config.lifespan; // years
        this.description = config.description;

        this.currentCharge = 0; // 0 to capacity
        this.isCharging = false;
    }

    // Buffer time at given load
    getBufferTime(loadKW) {
        if (loadKW <= 0) return Infinity;
        return this.capacity / loadKW; // hours
    }

    // Can support this power draw?
    canSupport(loadKW) {
        return loadKW <= this.peakOutput;
    }

    // Cost per cycle
    getCostPerCycle() {
        return this.cost / (this.lifespan * 365 * 2); // Assume 2 cycles/day
    }

    // State of Health
    getSOH() {
        return {
            capacity: this.capacity,
            voltage: this.voltage,
            peakOutput: this.peakOutput,
            chargeRate: (this.capacity / this.chargeTime).toFixed(1),
            dischargeRate: (this.capacity / this.dischargeTime).toFixed(1)
        };
    }
}

class Inverter {
    constructor(config) {
        this.id = config.id;
        this.name = config.name;
        this.power = config.power; // kW
        this.efficiency = config.efficiency; // 0.0-1.0
        this.cost = config.cost;
        this.description = config.description;
    }

    // Can handle this load?
    canHandle(loadKW) {
        return loadKW <= this.power;
    }

    // Energy loss
    getLoss(outputKW) {
        return outputKW * (1 - this.efficiency);
    }

    // Actual input needed for desired output
    getInputNeeded(outputKW) {
        return outputKW / this.efficiency;
    }
}

class EnergyScenario {
    constructor(config) {
        this.id = config.id;
        this.name = config.name;
        this.description = config.description;
        this.duration = config.duration; // hours
        this.load = config.load; // kW
    }

    // Energy needed for this scenario
    getTotalEnergy() {
        return this.duration * this.load; // kWh
    }

    // Can battery support entire scenario?
    canSupportWithBattery(battery) {
        return battery.capacity >= this.getTotalEnergy();
    }
}

class EnergyManagementSystem {
    constructor() {
        this.budget = null;
        this.battery = null;
        this.inverter = null;
        this.scenarios = [];
        this.productionLoad = 0; // From L1
    }

    async loadConfig() {
        try {
            const res = await fetch('/data/energy-config.json');
            const config = await res.json();

            this.budget = new EnergyBudget(config.systemConfig);
            this.scenarios = config.scenarios.map(s => new EnergyScenario(s));

            console.log('✅ Energy system loaded');
            return config;
        } catch (error) {
            console.error('❌ Failed to load energy config:', error);
        }
    }

    // Set production load from L1
    setProductionLoad(cardEnergyList) {
        this.productionLoad = cardEnergyList.reduce((sum, e) => sum + e, 0);
    }

    // Configure battery
    selectBattery(batteryConfig) {
        this.battery = new Battery(batteryConfig);
    }

    // Configure inverter
    selectInverter(inverterConfig) {
        this.inverter = new Inverter(inverterConfig);
    }

    // Total system status
    getSystemStatus() {
        const budgetInfo = this.budget.getInfo();
        
        return {
            grid: {
                limit: budgetInfo.gridLimit,
                available: budgetInfo.available,
                maxPeak: budgetInfo.maxPeak,
                safetyMargin: budgetInfo.safetyMargin
            },
            production: {
                currentLoad: this.productionLoad,
                isWithinBudget: this.productionLoad <= budgetInfo.available
            },
            battery: this.battery ? {
                name: this.battery.name,
                capacity: this.battery.capacity,
                bufferTime: this.battery.getBufferTime(this.productionLoad),
                canSupport: this.battery.canSupport(this.productionLoad)
            } : null,
            inverter: this.inverter ? {
                name: this.inverter.name,
                power: this.inverter.power,
                canHandle: this.inverter.canHandle(this.productionLoad),
                loss: this.inverter.getLoss(this.productionLoad)
            } : null
        };
    }

    // Design recommendation
    getRecommendation() {
        const status = this.getSystemStatus();
        const recs = [];

        if (!status.production.isWithinBudget) {
            recs.push('⚠️ Production load exceeds grid budget');
        }

        if (this.battery && !this.battery.canSupport(this.productionLoad)) {
            recs.push('⚠️ Battery cannot provide peak power for production');
        }

        if (this.inverter && !this.inverter.canHandle(this.productionLoad)) {
            recs.push('⚠️ Inverter undersized for production peak');
        }

        if (recs.length === 0) {
            recs.push('✅ System properly configured');
        }

        return recs;
    }

    // Debug info
    getDebugInfo() {
        return {
            budget: this.budget.getInfo(),
            battery: this.battery ? this.battery.getSOH() : null,
            inverter: this.inverter ? {
                power: this.inverter.power,
                efficiency: this.inverter.efficiency
            } : null,
            productionLoad: this.productionLoad
        };
    }
}

// 🚀 Export for global use
window.EnergyManagementSystem = EnergyManagementSystem;
window.EnergyBudget = EnergyBudget;
window.Battery = Battery;
window.Inverter = Inverter;
