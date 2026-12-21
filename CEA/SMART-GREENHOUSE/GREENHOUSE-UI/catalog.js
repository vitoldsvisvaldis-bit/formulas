// Copyright (c) 2026 Golden Greens Crop. All rights reserved.
// 🎴 Product Catalog System
// Based on Hearthstone card model

class ProductCard {
    constructor(data) {
        this.id = data.id;
        this.name = data.name;
        this.category = data.category;
        this.school = data.school;
        this.lineage = data.lineage;
        this.breeder = data.breeder;
        this.origin = data.origin;
        this.profiles = data.profiles;
        this.rarity = data.rarity;
        this.method = data.method;
        this.energyCost = data.energyCost;
        this.productionLoad = data.productionLoad;
        this.stabilityIndex = data.stabilityIndex;
        this.description = data.description;
        this.yearsActive = data.yearsActive;
        this.yield = data.yield;
        this.flowerTime = data.flowerTime;
    }

    render(metadata) {
        const schoolData = metadata.schools.find(s => s.id === this.school);
        const lineageData = metadata.lineages.find(l => l.id === this.lineage);
        const rarityData = metadata.rarities.find(r => r.id === this.rarity);

        const profileTags = this.profiles
            .map(pid => {
                const profile = metadata.profiles.find(p => p.id === pid);
                return profile ? `<span class="profile-tag">${profile.emoji} ${profile.name}</span>` : '';
            })
            .join('');

        const energyPercent = (this.energyCost / 7) * 100; // Max 7 kW

        return `
            <div class="card rarity-${this.rarity}">
                <div class="card-header">
                    <div class="card-title">
                        <div class="card-name">${this.name}</div>
                        <div class="card-breeder">${this.breeder}</div>
                    </div>
                    <div class="card-rarity ${this.rarity}">${rarityData.name}</div>
                </div>

                <div class="card-metadata">
                    <div class="meta-item">
                        <div class="meta-label">🏫 School</div>
                        <div class="meta-value">${schoolData.name}</div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">🧬 Lineage</div>
                        <div class="meta-value">${lineageData.abbr}</div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">🌍 Origin</div>
                        <div class="meta-value">${this.origin}</div>
                    </div>
                    <div class="meta-item">
                        <div class="meta-label">⏱️ Flower</div>
                        <div class="meta-value">${this.flowerTime} дн</div>
                    </div>
                </div>

                <div class="card-description">${this.description}</div>

                <div class="card-profiles">${profileTags}</div>

                <div class="card-energy">
                    <div style="display: flex; justify-content: space-between; margin-bottom: 4px;">
                        <span>⚡ Energy Cost</span>
                        <span style="font-weight: 600; color: #ff6b6b;">${this.energyCost} kW</span>
                    </div>
                    <div class="energy-bar">
                        <div class="energy-fill" style="width: ${energyPercent}%"></div>
                    </div>
                    <div style="font-size: 0.8em; color: #95a5a6; margin-top: 6px;">
                        📊 Load: ${this.productionLoad} | 🎯 Stability: ${(this.stabilityIndex * 100).toFixed(0)}%
                    </div>
                </div>
            </div>
        `;
    }
}

class CatalogSystem {
    constructor() {
        this.metadata = null;
        this.cards = [];
        this.filteredCards = [];
        this.currentFilters = {
            school: '',
            lineage: '',
            rarity: '',
            search: ''
        };
    }

    async loadData() {
        try {
            const [metaRes, cardsRes] = await Promise.all([
                fetch('/data/catalog-metadata.json'),
                fetch('/data/product-cards.json')
            ]);

            this.metadata = await metaRes.json();
            const cardsData = await cardsRes.json();

            this.cards = cardsData.cards.map(data => new ProductCard(data));
            this.filteredCards = [...this.cards];

            console.log(`✅ Loaded ${this.cards.length} cards`);
            this.initializeUI();
            this.render();
        } catch (error) {
            console.error('❌ Failed to load catalog:', error);
        }
    }

    initializeUI() {
        // Populate school filter
        const schoolSelect = document.getElementById('filter-school');
        this.metadata.schools.forEach(school => {
            const option = document.createElement('option');
            option.value = school.id;
            option.textContent = `${school.icon} ${school.name}`;
            schoolSelect.appendChild(option);
        });

        // Populate lineage filter
        const lineageSelect = document.getElementById('filter-lineage');
        this.metadata.lineages.forEach(lineage => {
            const option = document.createElement('option');
            option.value = lineage.id;
            option.textContent = `${lineage.abbr} — ${lineage.name}`;
            lineageSelect.appendChild(option);
        });

        // Populate rarity filter
        const raritySelect = document.getElementById('filter-rarity');
        this.metadata.rarities.forEach(rarity => {
            const option = document.createElement('option');
            option.value = rarity.id;
            option.textContent = `${rarity.name}`;
            raritySelect.appendChild(option);
        });

        // Attach listeners
        document.getElementById('filter-school').addEventListener('change', (e) => {
            this.currentFilters.school = e.target.value;
            this.applyFilters();
        });

        document.getElementById('filter-lineage').addEventListener('change', (e) => {
            this.currentFilters.lineage = e.target.value;
            this.applyFilters();
        });

        document.getElementById('filter-rarity').addEventListener('change', (e) => {
            this.currentFilters.rarity = e.target.value;
            this.applyFilters();
        });

        document.getElementById('filter-search').addEventListener('input', (e) => {
            this.currentFilters.search = e.target.value.toLowerCase();
            this.applyFilters();
        });
    }

    applyFilters() {
        this.filteredCards = this.cards.filter(card => {
            const matchSchool = !this.currentFilters.school || card.school === this.currentFilters.school;
            const matchLineage = !this.currentFilters.lineage || card.lineage === this.currentFilters.lineage;
            const matchRarity = !this.currentFilters.rarity || card.rarity === this.currentFilters.rarity;
            const matchSearch = !this.currentFilters.search ||
                card.name.toLowerCase().includes(this.currentFilters.search) ||
                card.breeder.toLowerCase().includes(this.currentFilters.search);

            return matchSchool && matchLineage && matchRarity && matchSearch;
        });

        this.render();
    }

    render() {
        const catalog = document.getElementById('catalog');
        const noResults = document.getElementById('no-results');
        const statTotal = document.getElementById('stat-total');
        const statEnergy = document.getElementById('stat-energy');

        if (this.filteredCards.length === 0) {
            catalog.style.display = 'none';
            noResults.style.display = 'block';
            statTotal.textContent = '0';
            statEnergy.textContent = '0.0';
            return;
        }

        catalog.style.display = 'grid';
        noResults.style.display = 'none';

        catalog.innerHTML = this.filteredCards
            .map(card => card.render(this.metadata))
            .join('');

        // Update stats
        statTotal.textContent = this.filteredCards.length;
        const avgEnergy = (this.filteredCards.reduce((sum, c) => sum + c.energyCost, 0) / this.filteredCards.length).toFixed(1);
        statEnergy.textContent = avgEnergy;
    }

    // 🎮 Game mechanics
    getCardsByRarity(rarity) {
        return this.cards.filter(c => c.rarity === rarity);
    }

    getCardsBySchool(school) {
        return this.cards.filter(c => c.school === school);
    }

    searchByProfile(profileId) {
        return this.cards.filter(c => c.profiles.includes(profileId));
    }

    getTotalEnergyBudget() {
        return this.cards.reduce((sum, c) => sum + c.energyCost, 0);
    }

    getStabilityScore() {
        const avgStability = this.cards.reduce((sum, c) => sum + c.stabilityIndex, 0) / this.cards.length;
        return (avgStability * 100).toFixed(0);
    }
}

// 🚀 Initialize on page load
const catalog = new CatalogSystem();
document.addEventListener('DOMContentLoaded', () => {
    catalog.loadData();
});
