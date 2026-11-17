
const { createApp } = Vue;

createApp({

    data() {
        return {
            email: "",
            password: ""
        };
    },

    methods: {

        login() {
            console.log("Email:", this.email);
            console.log("Password entered");
        }

    }

}).mount("#app");
