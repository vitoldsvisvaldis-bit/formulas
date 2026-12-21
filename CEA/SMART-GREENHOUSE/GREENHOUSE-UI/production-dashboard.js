// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
// 🚚 Production Dashboard Integration
// L1 (Product) + L2 (Energy) Integration

class ProductionSystem {
    constructor() {
        this.selectedCards = [];
        this.catalog = null;
        this.ems = new EnergyManagementSystem();
        this.gridLimit = 11;
        this.baseLoad = 3.5;
    }

    async initialize() {
        try {
            // Load energy config first
            const energyConfig = await this.ems.loadConfig();
            
            // Load products
            const cardsRes = await fetch('/data/product-cards.json');
            const cardsData = await cardsRes.json();
            
            const metaRes = await fetch('/data/catalog-metadata.json');
            const metadata = await metaRes.json();
            
            this.catalog = {
                cards: cardsData.cards,
                metadata: metadata,
                scenarios: energyConfig.scenarios
            };

            console.log('✅ Production system initialized');
            this.renderUI();
            this.updateEnergyStatus();
        } catch (error) {
            console.error('❌ Failed to initialize:', error);
        }
    }

    selectCard(cardId) {
        const card = this.catalog.cards.find(c => c.id === cardId);
        if (!card) return;

        const index = this.selectedCards.findIndex(c => c.id === cardId);
        if (index === -1) {
            this.selectedCards.push(card);
        } else {
            this.selectedCards.splice(index, 1);
        }

        this.renderUI();
        this.updateEnergyStatus();
    }

    clearSelection() {
        this.selectedCards = [];
        this.renderUI();
        this.updateEnergyStatus();
    }

    renderUI() {
        const list = document.getElementById('products-list');
        
        if (!this.catalog) return;

        list.innerHTML = this.catalog.cards
            .map(card => {
                const isSelected = this.selectedCards.some(c => c.id === card.id);
                return `
                    <div class="product-item ${isSelected ? 'selected' : ''}" 
                         onclick="productSystem.selectCard('${card.id}')">
                        <div class="product-info">
                            <div class="product-name">${card.name}</div>
                            <div class="product-meta">${card.breeder} • ${card.lineage}</div>
                        </div>
                        <div class="product-energy">⚡ ${card.energyCost} kW</div>
                    </div>
                `;
            })
            .join('');

        this.renderScenarios();
    }

    updateEnergyStatus() {
        const totalLoad = this.selectedCards.reduce((sum, c) => sum + c.energyCost, 0);
        const totalWithBase = totalLoad + this.baseLoad;
        const available = this.gridLimit - totalWithBase;
        const margin = this.gridLimit - 8; // Max peak is 8 kW

        // Update gauges
        const gridPercent = (totalWithBase / this.gridLimit) * 100;
        document.getElementById('grid-gauge').style.width = gridPercent + '%';
        document.getElementById('grid-load').textContent = totalWithBase.toFixed(1) + ' kW';
        document.getElementById('prod-load').textContent = totalLoad.toFixed(1) + ' kW';

        // Status colors
        const availableEl = document.getElementById('available');
        const marginEl = document.getElementById('margin');

        availableEl.textContent = Math.max(0, available).toFixed(1) + ' kW';
        marginEl.textContent = margin.toFixed(1) + ' kW';

        if (totalWithBase > this.gridLimit) {
            availableEl.className = 'status-value critical';
            marginEl.className = 'status-value critical';
        } else if (totalWithBase > 9) {
            availableEl.className = 'status-value warning';
            marginEl.className = 'status-value warning';
        } else {
            availableEl.className = 'status-value ok';
            marginEl.className = 'status-value ok';
        }

        this.updateBatteryInfo(totalLoad);
        this.updateRecommendations(totalLoad);
    }

    updateBatteryInfo(load) {
        if (!this.ems.battery) {
            document.getElementById('battery-box').style.display = 'none';
            return;
        }

        document.getElementById('battery-box').style.display = 'block';
        const battery = this.ems.battery;
        const bufferTime = battery.getBufferTime(load);

        document.getElementById('battery-cap').textContent = battery.capacity + ' kWh';
        document.getElementById('battery-time').textContent = 
            bufferTime === Infinity ? '∞' : bufferTime.toFixed(1) + ' h';
        document.getElementById('battery-peak').textContent = 
            battery.canSupport(load) ? '✅ Yes' : '❌ No';
    }

    updateRecommendations(load) {
        const recs = [];
        const totalWithBase = load + this.baseLoad;

        if (totalWithBase > this.gridLimit) {
            recs.push({
                text: '❌ Overload: Production exceeds grid limit',
                type: 'critical'
            });
        } else if (totalWithBase > 9) {
            recs.push({
                text: '⚠️ High load: Consider optimizing production',
                type: 'warning'
            });
        } else {
            recs.push({
                text: '✅ Grid load optimal',
                type: 'ok'
            });
        }

        if (this.selectedCards.length === 0) {
            recs.push({
                text: '📦 Select products to begin',
                type: 'ok'
            });
        } else {
            const avgStability = this.selectedCards.reduce((sum, c) => sum + c.stabilityIndex, 0) / this.selectedCards.length;
            if (avgStability < 0.80) {
                recs.push({
                    text: '⚠️ Low stability index: Consider adding IBL/S1 lines',
                    type: 'warning'
                });
            } else {
                recs.push({
                    text: `✅ Stability: ${(avgStability * 100).toFixed(0)}%`,
                    type: 'ok'
                });
            }
        }

        if (this.ems.battery) {
            const bufferTime = this.ems.battery.getBufferTime(load);
            if (bufferTime < 2) {
                recs.push({
                    text: '⚠️ Battery buffer < 2h: Consider larger capacity',
                    type: 'warning'
                });
            }
        }

        const recsEl = document.getElementById('recommendations');
        recsEl.innerHTML = recs.map(r => 
            `<div class="rec-item ${r.type}">${r.text}</div>`
        ).join('');
    }

    renderScenarios() {
        if (!this.catalog.scenarios) return;

        const grid = document.getElementById('scenarios-grid');
        const load = this.selectedCards.reduce((sum, c) => sum + c.energyCost, 0);

        grid.innerHTML = this.catalog.scenarios
            .map(scenario => {
                const totalEnergy = scenario.duration * (scenario.load + this.baseLoad);
                const batteryCapacity = this.ems.battery ? this.ems.battery.capacity : 30;
                const canSupport = totalEnergy <= batteryCapacity;

                return `
                    <div class="scenario-card">
                        <div class="scenario-name">${scenario.name}</div>
                        <div class="scenario-value">${totalEnergy.toFixed(1)}</div>
                        <div class="scenario-unit">kWh in ${scenario.duration}h</div>
                        <div style="margin-top: 8px; font-size: 0.8em; color: ${canSupport ? '#2ecc71' : '#e74c3c'};">
                            ${canSupport ? '✅ Supported' : '❌ Unsupported'}
                        </div>
                    </div>
                `;
            })
            .join('');
    }

    exportConfig() {
        const config = {
            selectedProducts: this.selectedCards.map(c => ({
                id: c.id,
                name: c.name,
                energyCost: c.energyCost
            })),
            totalEnergyDemand: this.selectedCards.reduce((sum, c) => sum + c.energyCost, 0),
            gridInfo: {
                gridLimit: this.gridLimit,
                baseLoad: this.baseLoad,
                systemCapacity: this.gridLimit - this.baseLoad
            },
            timestamp: new Date().toISOString()
        };

        console.log('📋 Exported Configuration:', config);
        alert('Configuration exported to console. Press F12 to view.');
    }
}

// 🚀 Initialize on page load
const productSystem = new ProductionSystem();

document.addEventListener('DOMContentLoaded', () => {
    productSystem.initialize();

    // Optional: Pre-select some battery for demo
    // productSystem.ems.selectBattery({
    //     id: 'battery-30k',
    //     name: '30 kWh Battery',
    //     capacity: 30,
    //     voltage: 400,
    //     chargeTime: 10,
    //     dischargeTime: 6,
    //     peakOutput: 12,
    //     cost: 11000,
    //     lifespan: 10,
    //     description: 'Оптимальный вариант'
    // });
});
