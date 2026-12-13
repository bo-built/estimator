document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        summaryData: {
            'production_estimates': {},
            'material_estimates': {},
        },
        summaryLoaded: false,

        comparativeClass(should_be_bigger, should_be_smaller) {
            if (should_be_bigger >= should_be_smaller) {
                return 'data-point_positive';
            } else {
                return 'data-point_negative';
            }
        },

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