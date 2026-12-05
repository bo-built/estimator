document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        project: null,
        projectLoaded: false,
        editDetails: false,
        editDraft: null,
        editProjectErrors: [],

        cancelEdit() {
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
            this.postUrl = fetchUrl;
            try {
                const response = await fetch(fetchUrl);
                this.project = await response.json();
                this.editDraft = clone(this.project);
            } catch (error) {
                console.error('Error fetching projects data:', error);
            } finally {
                this.projectLoaded = true;
            }
        }
    }));
});