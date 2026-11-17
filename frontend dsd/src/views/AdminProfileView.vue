

<template>
  <div class="admin-profile">
    <div class="profile-container">
      <div class="d-flex justify-content-start mb-3">
        <button
          class="btn btn-outline-secondary"
          @click="$emit('back')"
        >
          ← Back to Dashboard
        </button>
      </div>
      <div class="profile-header">
        <div class="profile-avatar">
          {{ admin.full_name ? admin.full_name.charAt(0).toUpperCase() : "A" }}
        </div>

        <h3>Admin Profile</h3>
        <p class="text-muted">Administrator Account</p>
      </div>

      <div v-if="loading" class="text-center p-3">
        Loading profile...
      </div>

      <div v-else-if="error" class="alert alert-danger">
        {{ error }}
      </div>

      <div v-else class="profile-details">
        <div class="detail-item">
          <label>Admin ID</label>
          <p>{{ admin.id || "Not available" }}</p>
        </div>

        <div class="detail-item">
          <label>Full Name</label>
          <p>{{ admin.full_name || "Not available" }}</p>
        </div>

        <div class="detail-item">
          <label>Email Address</label>
          <p>{{ admin.email || "Not available" }}</p>
        </div>

        <div class="detail-item">
          <label>Role</label>
          <p>{{ admin.role || "Admin" }}</p>
        </div>

        <div class="detail-item">
          <label>Account Status</label>
          <p>
            <span class="status-badge">
              {{ admin.is_active ? "Active" : "Inactive" }}
            </span>
          </p>
        </div>
      </div>

      <button class="btn btn-outline-primary mt-3" @click="loadProfile">
        Refresh Profile
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: "AdminProfileView",
  emits: ["back"],


  data() {
    return {
      admin: {},
      loading: false,
      error: ""
    };
  },

  mounted() {
    this.loadProfile();
  },

  methods: {
    async loadProfile() {
      this.loading = true;
      this.error = "";

      try {
        const response = await fetch(
          "http://localhost:5000/api/admin/profile",
          {
            method: "GET",
            credentials: "include"
          }
        );

        const result = await response.json();

        if (!response.ok) {
          throw new Error(result.error || "Unable to load admin profile");
        }

        this.admin = result.admin || result;
      } catch (err) {
        this.error = err.message;
      } finally {
        this.loading = false;
      }
    }
  }
};
</script>

<style scoped>
.admin-profile {
  padding: 25px;
}

.profile-container {
  max-width: 650px;
  margin: 20px auto;
  padding: 30px;
  background: white;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
}

.profile-header {
  text-align: center;
  margin-bottom: 30px;
}

.profile-avatar {
  width: 85px;
  height: 85px;
  margin: 0 auto 15px;
  border-radius: 50%;
  background: #e7efff;
  color: #2455a4;
  display: flex;
  justify-content: center;
  align-items: center;
  font-size: 32px;
  font-weight: bold;
}

.profile-details {
  border-top: 1px solid #eee;
}

.detail-item {
  padding: 15px 5px;
  border-bottom: 1px solid #eee;
}

.detail-item label {
  color: #777;
  font-size: 13px;
  margin-bottom: 5px;
}

.detail-item p {
  margin-bottom: 0;
  font-weight: 500;
}

.status-badge {
  display: inline-block;
  padding: 5px 12px;
  background: #d1e7dd;
  color: #146c43;
  border-radius: 20px;
  font-size: 13px;
}
</style>
