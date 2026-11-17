
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between mb-4">
      <h3>Examiner Profile</h3>

      <button
        class="btn btn-outline-secondary"
        @click="$router.push('/examiner/dashboard')"
      >
        Back to Dashboard
      </button>
    </div>

    <div class="card shadow-sm">
      <div class="card-body p-4">

        <div v-if="error" class="alert alert-danger">
          {{ error }}
        </div>

        <div v-if="message" class="alert alert-success">
          {{ message }}
        </div>

        <h5 class="mb-3">Account Information</h5>

        <div class="mb-3">
          <label class="form-label">Examiner ID</label>
          <input
            class="form-control"
            :value="profile.id || ''"
            disabled
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Full Name</label>
          <input
            v-model="profile.full_name"
            class="form-control"
            disabled
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Email</label>
          <input
            v-model="profile.email"
            type="email"
            class="form-control"
            disabled
          />
        </div>

        <hr />

        <h5 class="mb-3">Professional Information</h5>

        <div class="mb-3">
          <label class="form-label">Contact Details</label>
          <input
            v-model="profile.contact_details"
            class="form-control"
            placeholder="Enter your contact number"
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Department</label>
          <input
            v-model="profile.department"
            class="form-control"
            placeholder="Enter your department"
          />
        </div>

        <div class="mb-3">
          <label class="form-label">Profile Status</label>
          <input
            class="form-control"
            :value="profile.profile_status || 'PEDNING'"
            disabled
          />
        </div>

        <button
          class="btn btn-primary"
          @click="updateProfile"
          :disabled="saving"
        >
          {{ saving ? 'Saving...' : 'Update Profile' }}
        </button>

      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ExaminerProfileView',

  data() {
    return {
      profile: {
        id: '',
        full_name: '',
        email: '',
        contact_details: '',
        department: '',
        profile_status: ''
      },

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
        const response = await fetch(
          'http://localhost:5000/api/examiner/profile',
          {
            credentials: 'include'
          }
        )

        const result = await response.json()

        if (!response.ok) {
          throw new Error(result.error || 'Unable to load profile')
        }

        this.profile = {
          ...this.profile,
          ...(result.profile || result)
        }

      } catch (err) {
        this.error = err.message
      }
    },

    async updateProfile() {
      this.saving = true
      this.error = ''
      this.message = ''

      try {
        const response = await fetch(
          'http://localhost:5000/api/examiner/profile',
          {
            method: 'PUT',
            credentials: 'include',
            headers: {
              'Content-Type': 'application/json'
            },

            body: JSON.stringify({
              contact_details: this.profile.contact_details,
              department: this.profile.department
            })
          }
        )

        const result = await response.json()

        if (!response.ok) {
          throw new Error(result.error || 'Unable to update profile')
        }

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
