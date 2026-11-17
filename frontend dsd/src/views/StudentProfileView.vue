
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between mb-4">
      <h3>Student Profile</h3>
      <button class="btn btn-outline-secondary" @click="$router.push('/student/dashboard')">
        Back to Dashboard
      </button>
    </div>

    <div class="card shadow-sm">
      <div class="card-body p-4">
        <div v-if="error" class="alert alert-danger">{{ error }}</div>
        <div v-if="message" class="alert alert-success">{{ message }}</div>

        <div class="mb-3">
          <label class="form-label">Student ID</label>
          <input class="form-control" :value="profile.id || ''" disabled />
        </div>

        <div class="mb-3">
          <label class="form-label">Full Name</label>
          <input v-model="profile.full_name" class="form-control" />
        </div>

        <div class="mb-3">
          <label class="form-label">Email</label>
          <input v-model="profile.email" type="email" class="form-control" />
        </div>

        <button class="btn btn-primary" @click="updateProfile" :disabled="saving">
          {{ saving ? 'Saving...' : 'Update Profile' }}
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'StudentProfileView',

  data() {
    return {
      profile: { id: '', full_name: '', email: '' },
      saving: false,
      error: '',
      message: ''
    }
  },

  mounted() {
    this.loadProfile()
  },

  methods: {
    async loadProfile() {
      try {
        const response = await fetch('http://localhost:5000/api/student/profile', {
          credentials: 'include'
        })
        const result = await response.json()
        if (!response.ok) throw new Error(result.error || 'Unable to load profile')
        this.profile = result.profile || result
      } catch (err) {
        this.error = err.message
      }
    },

    async updateProfile() {
      this.saving = true
      this.error = ''
      this.message = ''

      try {
        const response = await fetch('http://localhost:5000/api/student/profile', {
          method: 'PUT',
          credentials: 'include',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            full_name: this.profile.full_name,
            email: this.profile.email
          })
        })
        const result = await response.json()
        if (!response.ok) throw new Error(result.error || 'Unable to update profile')
        this.message = result.message || 'Profile updated successfully.'
        await this.loadProfile()
      } catch (err) {
        this.error = err.message
      } finally {
        this.saving = false
      }
    }
  }
}
</script>
