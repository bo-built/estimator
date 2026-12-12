document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        summaryData: {},
        summaryLoaded: false,

        async initApp(fetchUrl) {

            try {
                const response = await fetch(fetchUrl);
                this.summaryData = await response.json();
            } catch (error) {
                console.error('Error fetching summary data:', error);
            } finally {
                this.summaryLoaded = true;
            }
        }
    }));
});