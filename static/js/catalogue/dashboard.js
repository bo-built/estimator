document.addEventListener('alpine:init', () => {
    Alpine.data('dashboardApp', () => ({
        catalogue: [],
        categories: [],
        catalogueLoaded: false,
        editItem: null,
        editDraft: {},
        newItemDraft: {},
        hasErrors: false,
        showNewItem: false,
        postUrl: null,
        categoryUrl: null,
        deleteItemModal: null,
        deleteTarget: { name: null, pk: null },
        filterTerm: '',
        filterCatalogue: [],

        getBlankItem() {
            return {
                pk: 0,
                name: null,
                code: null,
                cost_rate: null,
                charge_multiplier: null,
                charge_rate: 0,
                errors: {
                    name: false,
                    code: false,
                    cost_rate: false,
                    charge_multiplier: false,
                },
            }
        },

        resetNewItemDraft() {
            // Resets the object assigned to the new item form
            this.newItemDraft = this.getBlankItem();
        },

        initializeItemDraft() {
            // Resets the object assigned to the new item form
            this.editDraft = this.getBlankItem();
        },

        updateChargeRate(targetItem) {
            // Checks if the cost_rate and charge_multiplier of the target item are
            // valid numbers - if so, update the charge_rate for the same target item
            // works for a creating a new item and editing an existing one
            const cost = parseFloat(targetItem.cost_rate) || 0;
            const multiplier = parseFloat(targetItem.charge_multiplier) || 0;
            targetItem.charge_rate = (cost * multiplier).toFixed(2);
        },

        setEditItem(item) {
            // sets the given item as the currently editing item by cloning
            // the properties of item to editDraft
            this.hasErrors = false;
            this.editItem = item;
            this.editDraft = { ...item };
            this.editDraft.errors = {
                name: false,
                code: false,
                cost_rate: false,
                charge_multiplier: false,
            };
        },

        routeCancelItem(item) {
            // Determings if the incoming item is a new item or an existing one
            // by checking for the existence of PK
            // Routes the actions to take based on whether it is new or existing
            if (item.pk != 0) {
                this.cancelEditItem(item);
            } else {
                this.showNewItem = false;
                this.resetNewItemDraft();
            }
        },

        cancelEditItem(item) {
            // Toggles the currently targeted editItem to null, resets error flag
            this.hasErrors = false;
            //Object.assign(this.editItem, this.editDraft);
            this.editItem = null;
        },

        nameIsDuplicate(draftToCheck) {
            // Checks given draftToCheck - either an editItem or newItem
            // against the existing names to make sure no dupes are submitted
            const draftName = draftToCheck.name?.trim().toLowerCase();
            if (!draftName) return false;

            return this.catalogue.some(item =>
                item.pk !== draftToCheck.pk &&
                item.name?.trim().toLowerCase() === draftName
            );
        },

        codeIsDuplicate(draftToCheck) {
            // Checks given draftToCheck - either an editItem or newItem
            // against the existing SKUs to make sure no dupes are submitted
            const draftSku = draftToCheck.code?.trim().toLowerCase();
            if (!draftSku) return false;

            return this.catalogue.some(item =>
                item.pk !== draftToCheck.pk &&
                item.code?.trim().toLowerCase() === draftSku
            );
        },

        clearErrorDisplays(item) {
            // Clear item errors
            item.errors.name = false;
            item.errors.code = false;
            item.errors.cost_rate = false;
            item.errors.charge_multiplier = false;
        },

        checkForErrors(item) {
            // Check if the form input for given number has errors
            this.clearErrorDisplays(item);
            let hasErrors = false;
            if (!item.name?.trim() || this.nameIsDuplicate(item)) {
                item.errors.name = true;
                hasErrors = true;
            }
            if (!item.code?.trim() || this.codeIsDuplicate(item)) {
                item.errors.code = true;
                hasErrors = true;
            }
            if (!validNumber(item.cost_rate)) {
                item.errors.cost_rate = true;
                hasErrors = true;

            }
            if (!validNumber(item.charge_multiplier)) {
                item.errors.charge_multiplier = true;
                hasErrors = true;
            }
            return hasErrors;
        },

        routeItemSaveAction(item) {
            // Determings if the incoming item is a new item or an existing one
            // by checking for the existence of PK
            // Routes the actions to take based on whether it is new or existing

            let hasErrors = this.checkForErrors(item);
            if (!hasErrors) {
                if (item.pk != 0) {
                    this.saveChangesToEditItem(item);
                } else {
                    this.createNewItem(item);
                }
            }
        },

        async createNewItem(item) {
            // Async function to update the current editItem from the editDraft
            // Is called from routeItemSaveAction, which checks for errors first
            try {
                let payload = this.newItemDraft;
                let selected_category = this.categories.find(c => c.pk == this.newItemDraft.category);
                payload['category'] = selected_category
                const response = await fetch(this.postUrl, {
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
                    // TODO: insert alphabetically
                    this.catalogue.unshift(data.item);
                    this.resetNewItemDraft();
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        async saveChangesToEditItem(item) {
            // Async function to update the current editItem from the editDraft
            // Is called from routeItemSaveAction, which checks for errors first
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
                    return;
                } else {
                    Object.assign(this.item, data.data);
                    this.editItem = null;
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        openDeleteModal(item) {
            this.deleteTarget = item;
            this.deleteItemModal.show();
        },

        closeDeleteModal() {
            this.deleteItemModal.hide();
        },

        async deleteItem(item) {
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
                    this.catalogue = this.catalogue.filter(i => i.pk !== item.pk);
                    this.closeDeleteModal();
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        get filterCatalogue() {
            const query = this.filterTerm.trim().toLowerCase();
            if (!query) return this.catalogue;

            return this.catalogue.filter(item => {
                const nameMatch = item.name?.toLowerCase().includes(query);
                const codeMatch = item.code?.toLowerCase().includes(query);
                const categoryMatch = item.category.name?.toLowerCase().includes(query);
                return nameMatch || codeMatch || categoryMatch;
            });
        },

        async initDashoard(fetchUrl, categoryUrl) {
            this.deleteItemModal = new bootstrap.Modal(this.$refs.deleteItemModal);
            this.$refs.deleteItemModal.addEventListener('hide.bs.modal', () => {
                if (document.activeElement instanceof HTMLElement) {
                    document.activeElement.blur();
                }
            });

            this.resetNewItemDraft();
            this.initializeItemDraft();
            this.postUrl = fetchUrl;
            this.categoryUrl = categoryUrl;
            try {
                const catalogue_response = await fetch(fetchUrl);
                this.catalogue = await catalogue_response.json();

                const category_response = await fetch(categoryUrl);
                this.categories = await category_response.json();
            } catch (error) {
                console.error('Error fetching catalogue data:', error);
            } finally {
                this.catalogueLoaded = true;
            }
        }
    }));
});