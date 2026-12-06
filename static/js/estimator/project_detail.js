document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        project: {},
        projectApiUrl: null,
        projectLoaded: false,
        materialLoaded: false,
        workLoaded: false,
        editDetails: false,
        editDraft: {},
        editProjectErrors: [],
        materials: [],
        work: [],
        workItemDraft: { pk: 0 },
        materialItemDraft: { pk: 0 },

        toggleWorkItemEdit(item) {
            if (this.workItemDraft.pk === item.pk) {
                this.workItemDraft = { pk: 0 };
            } else {
                this.workItemDraft = clone(item);
            }
        },

        toggleMaterialItemEdit(item) {
            if (this.materialItemDraft.pk === item.pk) {
                this.materialItemDraft = { pk: 0 };
            } else {
                this.materialItemDraft = clone(item);
            }
        },

        async updateMaterialItem(item) {
            let payload = clone(item);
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
                    Object.assign(item, payload);
                    this.materialItemDraft = { pk: 0 };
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
                    Object.assign(this.project, this.editDraft);
                    this.editDetails = false;
                }
            } catch (error) {
                console.error('Failed to update item:', error);
            }
        },

        async initApp(fetchUrl) {
            this.projectApiUrl = fetchUrl;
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
                    const workResponse = await fetch(this.project.work_api_url);
                    this.work = await workResponse.json();
                } catch (error) {
                    console.error('Error fetching work data:', error);
                } finally {
                    this.workLoaded = true;
                }

                this.projectLoaded = true;
            }
        }
    }));
});