document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        get_user_api: null,
        demo_user_generated: false,
        create_demo_api_url: null,
        generate_demo_error: null,
        generate_demo_status: 'static',
        user: {},
        user_loaded: false,

        async generateDemoUser() {
            this.generate_demo_status = 'loading';
            const csrftoken = getCookie('csrftoken');
            const response = await fetch(this.create_demo_api_url, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken
                },
                body: JSON.stringify({})
            });
            const data = await response.json();

            if (!response.ok) {
                //console.error('Server error:', data.message);
                this.generate_demo_status = 'error';
                return;
            } else {
                this.generate_demo_status = 'success';
                this.user = data.user;
            }
        },

        async initPage(get_user_api, create_demo_api_url) {
            this.create_demo_api_url = create_demo_api_url;
            this.get_user_api = get_user_api;
            const response = await fetch(this.get_user_api, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                },
            });
            const data = await response.json();
            this.user = data;
            const isEmpty =
                this.user !== null &&
                typeof this.user === "object" &&
                Object.keys(this.user).length === 0;
            if (isEmpty) {
                this.user = null;
            }
            this.user_loaded = true;
        },
    }));
});