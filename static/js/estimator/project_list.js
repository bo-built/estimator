document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        projects: [],
        projectsLoaded: false,
        newProjectError: null,
        newProject: { project_name: null, description: null },
        deleteItemModal: null,
        deleteTarget: { project_name: null, pk: null },
        newItemModal: null,

        resetNewProject() {
            this.newProject = { project_name: null, description: null };
            this.newProjectError = null;
        },

        async submitNewProject() {
            this.newProjectError = null;
            const payload = {
                project_name: this.newProject.project_name,
                description: this.newProject.description,
            }
            const response = await fetch(this.postUrl, {
                method: 'POST',
                payload: payload,
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': getCookie('csrftoken'),
                },
                body: JSON.stringify(payload),
            });
            const data = await response.json();

            if (!response.ok) {
                console.error('Validation errors:', data);
                this.newProjectError = Object.values(data.message).flat();
                return;
            } else {
                // TODO: insert alphabetically
                this.projects.push(data.project);
                this.closeNewItemModal();
                this.resetNewProject();
            }
        },

        openNewItemModal(item) {
            this.newItemModal.show();
        },

        closeNewItemModal() {
            this.newItemModal.hide();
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
                const response = await fetch(item.api_url + 'delete/', {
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
                    this.projects = this.projects.filter(i => i.pk !== item.pk);
                    this.closeDeleteModal();
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        async initApp(fetchUrl) {

            this.deleteItemModal = new bootstrap.Modal(this.$refs.deleteItemModal);
            this.$refs.deleteItemModal.addEventListener('hide.bs.modal', () => {
                if (document.activeElement instanceof HTMLElement) {
                    document.activeElement.blur();
                }
            });

            this.newItemModal = new bootstrap.Modal(this.$refs.newItemModal);
            this.$refs.newItemModal.addEventListener('hide.bs.modal', () => {
                if (document.activeElement instanceof HTMLElement) {
                    document.activeElement.blur();
                }
            });

            this.postUrl = fetchUrl;
            try {
                const response = await fetch(fetchUrl);
                this.projects = await response.json();
            } catch (error) {
                console.error('Error fetching projects data:', error);
            } finally {
                this.projectsLoaded = true;
            }
        }
    }));
});