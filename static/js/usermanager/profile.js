document.addEventListener('alpine:init', () => {
    Alpine.data('pageApp', () => ({
        profileErrors: [],
        profileData: {},
        profile: {},
        editProfile: false,
        profileUpdateSuccess: false,

        editPassword: false,
        passwordErrors: [],
        passwordData: {},
        loginRequired: false,

        togglePasswordEditState() {
            this.passwordData = {};
            this.editPassword = !this.editPassword;
        },

        async handleUpdatePassword(patch_url) {
            this.passwordErrors = [];
            const csrftoken = getCookie('csrftoken');
            const response = await fetch(patch_url, {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken
                },
                body: JSON.stringify(this.passwordData)
            });
            const data = await response.json();

            if (!response.ok) {
                if (data.message && typeof data.message === 'object') {
                    this.passwordErrors = Object.values(data.message).flat();
                } else if (typeof data.message === 'string') {
                    this.passwordErrors.push(data.message);
                } else {
                    console.error('Server error:', data);
                    this.passwordErrors.push('So sorry - an unknown error occurred! Try again?');
                }
                return;
            } else {
                this.loginRequired = true;
            }
        },

        toggleProfileEditState() {
            // switches the edit state for the profile
            this.profileErrors = [];
            this.profileUpdateSuccess = false;
            if (!this.editProfile) {
                // turn on editProfile
                // Ensure draft matches the latest saved profile before opening form
                this.profileData = clone(this.profile);
                this.isEditing = true;
            } else {
                // turn off
                // Discard draft changes by overwriting with a fresh clone
                this.profileData = clone(this.profile);
                this.isEditing = false;
            }
            this.editProfile = !this.editProfile;
        },

        async handleUpdateSubmit(patch_url) {
            this.profileErrors = [];
            this.profileUpdateSuccess = false;
            const csrftoken = getCookie('csrftoken');
            const response = await fetch(patch_url, {
                method: 'PATCH',
                headers: {
                    'Content-Type': 'application/json',
                    'X-CSRFToken': csrftoken
                },
                body: JSON.stringify(this.profileData)
            });
            const data = await response.json();

            if (!response.ok) {
                //console.error('Server error:', data.message);

                if (data.message && typeof data.message === 'object') {
                    this.profileErrors = Object.values(data.message).flat();
                } else if (typeof data.message === 'string') {
                    this.profileErrors.push(data.message);
                } else {
                    console.error('Server error:', data);
                    this.profileErrors.push('So sorry - an unknown error occurred! Try again?');
                }
                return;
            } else {
                this.profile = clone(this.profileData);
                this.editProfile = false;
                this.profileUpdateSuccess = true;
            }
        },

        async initPage(fetch_url) {
            const response = await fetch(fetch_url, {
                method: 'GET',
                headers: {
                    'Content-Type': 'application/json',
                },
            });
            const data = await response.json();
            this.profileData = clone(data); // form draft
            this.profile = data;
        },
    }));
});