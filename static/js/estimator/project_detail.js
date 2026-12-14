document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        project: {work_calculation: {}, materials_calculation: {}},
        projectApiUrl: null,
        projectLoaded: false,
        materialLoaded: false,
        prodProcessLoaded: false,
        editDetails: false,
        editDraft: {},
        editProjectErrors: [],
        materials: [],
        productionProcesses: [],
        estimateItemDraft: {},
        prodProcessCatalogueApi: null,
        materialCatalogueApi: null,
        materialCatalogue: [],
        prodProcessCatalogueApi: [],
        productionProcessesCatalogue: [],
        addItemModal: null,
        addItemIsActive: false,
        activeCatalogue: [],
        quantityDisplayString: 'Quantity',
        catalogueType: null,
        catalogueAddUrl: null,
        filterTerm: '',
        oneOffItem: {},
        completeProjectModal: null,
        deleteItemModal: null,

        get filterCatalogue() {
            const query = this.filterTerm.trim().toLowerCase();
            if (!query) return this.activeCatalogue;

            this.oneOffItem.name = this.filterTerm.trim();

            return this.activeCatalogue.filter(item => {
                const nameMatch = item.name?.toLowerCase().includes(query);
                const codeMatch = item.code?.toLowerCase().includes(query);
                return nameMatch || codeMatch
            });
        },

        estimateItemRowStyle(item) {
            if (this.itemIsBeingEdited(item)) {
                return '';
            } else {
                if (item.realized_cost > item.estimated_cost) {
                    return 'background-color: #f8d7da;'; // Bootstrap danger background color
                } else if (item.realized_cost <= item.estimated_cost) {
                    return 'background-color: #d4edda;'; // Bootstrap success background color
                } else {
                    return '';
                }
            }
        },

        resetEstimateItemDraft() {
            this.estimateItemDraft = { pk: 0, estimate_type: '', api_url: '' };
        },

        itemIsBeingEdited(item) {
            return this.estimateItemDraft.pk === item.pk &&
                this.estimateItemDraft.estimate_type === item.estimate_type;
        },

        toggleEstimateItemEdit(item) {
            if (this.estimateItemDraft.pk === item.pk) {
                this.resetEstimateItemDraft();
            } else {
                this.estimateItemDraft = clone(item);
            }
        },

        async updateEstimateItem(item) {
            let payload = clone(this.estimateItemDraft);
            try {
                const response = await fetch(item.api_url, {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify(payload),
                });

                const data = await response.json();

                if (!response.ok) {
                    console.error('Validation errors:', data);
                    return;
                } else {
                    const projectResponse = await fetch(this.projectApiUrl);
                    this.project = await projectResponse.json();
                    Object.assign(item, data.estimate_item);
                    this.resetEstimateItemDraft();
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        cancelEditProjectDetail() {
            this.editDraft = clone(this.project);
            this.editDetails = false;
            this.editProjectErrors = [];
        },

        async updateProjectDetails() {
            this.editProjectErrors = [];
            try {
                let payload = this.editDraft;
                const response = await fetch(this.editDraft.api_url, {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify(payload),
                });

                const data = await response.json();

                if (!response.ok) {
                    console.error('Validation errors:', data);
                    this.editProjectErrors = Object.values(data.message).flat();
                    return;
                } else {
                    Object.assign(this.project, data.project);
                    this.editDetails = false;
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        closeCompleteModal() {
            this.completeProjectModal.hide();
        },

        async updateProjectState(new_state) {
            try {
                const response = await fetch(this.project.api_url + 'move/', {
                    method: 'PATCH',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify({ state: new_state }),
                });

                const data = await response.json();

                if (!response.ok) {
                    console.error('Errors:', data);
                    return;
                } else {
                    Object.assign(this.project, data.project);
                    this.closeCompleteModal();
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        async showMaterialCatalogue() {
            if (this.materialCatalogue.length == 0) {
                await this.initMaterialCatalogue();
            }
            this.filterTerm = '';
            this.quantityDisplayString = 'Quantity';
            this.catalogueType = 'materials';
            this.catalogueAddUrl = this.project.materials_api_url;
            this.activeCatalogue = this.materialCatalogue;
            this.addItemIsActive = true;
            this.addItemModal.show();

        },

        async initMaterialCatalogue() {
            try {
                const response = await fetch(this.materialCatalogueApi);
                this.materialCatalogue = await response.json();
            } catch (error) {
                console.error('Error fetching catalogue data:', error);
            } finally {
                this.catalogueType = 'materials';
                return;
            }
        },

        async showProcessCatalogue() {
            if (this.productionProcessesCatalogue.length == 0) {
                await this.initProdProcessCatalogue();
            }
            this.filterTerm = '';
            this.quantityDisplayString = 'Hours';
            this.catalogueType = 'prod_process';
            this.catalogueAddUrl = this.project.production_process_api_url;
            this.activeCatalogue = this.productionProcessesCatalogue;
            this.addItemIsActive = true;
            this.addItemModal.show();

        },

        async initProdProcessCatalogue() {
            try {
                const response = await fetch(this.prodProcessCatalogueApi);
                this.productionProcessesCatalogue = await response.json();
            } catch (error) {
                console.error('Error fetching catalogue data:', error);
            } finally {
                return;
            }
        },

        setEstimateItemPayload(item) {
            if (Object.hasOwn(item, 'pk')) {
                return {
                    source_item_pk: item.pk,
                    estimate_item: {
                        estimated_quantity: item.estimated_quantity
                    }
                }
            } else {
                return {
                    name: item.name,
                    estimated_quantity: item.estimated_quantity,
                    cost_rate: item.cost_rate,
                    charge_multiplier: item.charge_multiplier,
                }
            }
        },

        async addItemToEstimate(item) {

            if (item.estimated_quantity > 0) {
                try {
                    let payload = this.setEstimateItemPayload(item);
                    const response = await fetch(this.catalogueAddUrl, {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                            'X-CSRFToken': getCookie('csrftoken'),
                        },
                        body: JSON.stringify(payload),
                    });

                    const data = await response.json();

                    if (!response.ok) {
                        console.error('Validation errors:', data);
                        return;
                    } else {
                        const projectResponse = await fetch(this.projectApiUrl);
                        this.project = await projectResponse.json();

                        if (this.catalogueType == 'prod_process') {
                            const prodProcessResponse = await fetch(this.project.production_process_api_url);
                            this.productionProcesses = await prodProcessResponse.json();
                        } else {
                            const materialsResponse = await fetch(this.project.materials_api_url);
                            this.materials = await materialsResponse.json();
                        }
                        item.estimated_quantity = '';
                        this.filterTerm = '';
                        this.oneOffItem = {};
                    }
                } catch (error) {
                    console.error('Failed to add item:', error);
                }
            }
        },

        closeItemCatalogue() {
            this.addItemIsActive = false;
            this.addItemModal.hide();
        },

        showDeleteItem() {
            this.deleteItemModal.show();
        },

        closeDeleteItem() {
            this.deleteItemModal.hide();
        },

        async deleteItemFromProject(item) {
            try {
                let payload = {};
                const response = await fetch(item.api_url, {
                    method: 'DELETE',
                    headers: {
                        'Content-Type': 'application/json',
                        'X-CSRFToken': getCookie('csrftoken'),
                    },
                    body: JSON.stringify(payload),
                });

                const data = await response.json();

                if (!response.ok) {
                    console.error('Validation errors:', data);
                    return;
                } else {
                    this.toggleEstimateItemEdit(item);
                    if (item.estimate_type == 'material') {
                        this.materials = this.materials.filter(i => i.pk !== item.pk);
                    } else {
                        this.productionProcesses = this.productionProcesses.filter(i => i.pk !== item.pk);
                    }

                    const projectResponse = await fetch(this.projectApiUrl);
                    this.project = await projectResponse.json();
                    this.closeDeleteItem();
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        updateItemCharges(targetItem) {
            // Checks if the cost_rate and charge_multiplier of the target item are
            // valid numbers - if so, update the charge_rate for the same target item
            // works for a creating a new item and editing an existing one
            const cost = parseFloat(targetItem.cost_rate) || 0;
            const multiplier = parseFloat(targetItem.charge_multiplier) || 0;
            const quantity = parseFloat(targetItem.estimated_quantity) || 0;
            const actual_quantity = parseFloat(targetItem.actual_quantity) || null;
            targetItem.estimated_cost = (cost * quantity).toFixed(2);
            targetItem.estimated_charge = (cost * quantity * multiplier).toFixed(2);
            if (actual_quantity !== null) {
                targetItem.realized_cost = (cost * actual_quantity).toFixed(2);
                targetItem.realized_profit = targetItem.estimated_charge - targetItem.realized_cost;
            }
        },

        async initApp(projectApIUrl, prodProcessCatalogueApi, materialCatalogueApi) {
            this.resetEstimateItemDraft();
            this.projectApiUrl = projectApIUrl;
            this.prodProcessCatalogueApi = prodProcessCatalogueApi;
            this.materialCatalogueApi = materialCatalogueApi;


            this.addItemModal = new bootstrap.Modal(this.$refs.addItemModal);
            this.$refs.addItemModal.addEventListener('hide.bs.modal', () => {
                if (document.activeElement instanceof HTMLElement) {
                    document.activeElement.blur();
                }
            });

            this.completeProjectModal = new bootstrap.Modal(this.$refs.completeProjectModal);
            this.$refs.completeProjectModal.addEventListener('hide.bs.modal', () => {
                if (document.activeElement instanceof HTMLElement) {
                    document.activeElement.blur();
                }
            });

            this.deleteItemModal = new bootstrap.Modal(this.$refs.deleteItemModal);
            this.$refs.deleteItemModal.addEventListener('hide.bs.modal', () => {
                if (document.activeElement instanceof HTMLElement) {
                    document.activeElement.blur();
                }
            });

            try {
                const projectResponse = await fetch(this.projectApiUrl);
                this.project = await projectResponse.json();
                this.editDraft = clone(this.project);

            } catch (error) {
                console.error('Error fetching projects data:', error);
            } finally {
                try {
                    const materialsResponse = await fetch(this.project.materials_api_url);
                    this.materials = await materialsResponse.json();
                } catch (error) {
                    console.error('Error fetching materials data:', error);
                } finally {
                    this.materialLoaded = true;
                }

                try {
                    const prodProcessResponse = await fetch(this.project.production_process_api_url);
                    this.productionProcesses = await prodProcessResponse.json();
                } catch (error) {
                    console.error('Error fetching work data:', error);
                } finally {
                    this.prodProcessLoaded = true;
                }

                this.projectLoaded = true;
            }
        }
    }));
});