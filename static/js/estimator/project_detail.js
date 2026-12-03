document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        project: null,
        projectLoaded: false,

        async initApp(fetchUrl) {
            this.postUrl = fetchUrl;
            try {
                const response = await fetch(fetchUrl);
                this.project = await response.json();
            } catch (error) {
                console.error('Error fetching projects data:', error);
            } finally {
                this.projectLoaded = true;
            }
        }
    }));
});