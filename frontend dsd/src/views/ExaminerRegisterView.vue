<template>
  <div class="container min-vh-100 d-flex align-items-center justify-content-center bg-light py-4">
    <div class="card shadow p-4 register-card">
      <h2 class="text-center fw-bold">Examiner Registration</h2>
      <p class="text-center text-muted">Apply for an examiner account</p>

      <form @submit.prevent="registerExaminer">
        <div class="mb-3">
          <label class="form-label">Full Name</label>
          <input v-model.trim="full_name" class="form-control" required maxlength="100">
        </div>

        <div class="mb-3">
          <label class="form-label">Email Address</label>
          <input v-model.trim="email" type="email" class="form-control" required>
        </div>

        <div class="mb-3">
          <label class="form-label">Password</label>
          <input v-model="password" type="password" class="form-control" required minlength="8">
        </div>

        <div v-if="message" class="alert" :class="isError ? 'alert-danger' : 'alert-success'">
          {{ message }}
        </div>

        <button class="btn btn-primary w-100" :disabled="loading">
          {{ loading ? 'Submitting...' : 'Submit Registration' }}
        </button>
      </form>

      <p class="text-center mt-3 mb-0">
        Already have an account?
        <router-link to="/login">Login</router-link>
      </p>
      <p class="text-muted text-center small mt-2">
        Your account will require Admin approval before login.
      </p>
    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

export default {
  setup() {
    const router = useRouter()
    const full_name = ref('')
    const email = ref('')
    const password = ref('')
    const message = ref('')
    const isError = ref(false)
    const loading = ref(false)

    const registerExaminer = async () => {
      message.value = ''
      loading.value = true

      try {
        const response = await fetch('http://localhost:5000/api/examiner_register', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({
            full_name: full_name.value,
            email: email.value,
            password: password.value
          })
        })

        const result = await response.json()

        if (!response.ok) {
          isError.value = true
          message.value = result.error || result.message || 'Registration failed.'
          return
        }

        isError.value = false
        message.value = result.message || 'Registration submitted. Await Admin approval.'

        setTimeout(() => router.push('/login'), 1800)
      } catch (error) {
        isError.value = true
        message.value = 'Unable to connect to the server.'
      } finally {
        loading.value = false
      }
    }

    return {
      full_name, email, password, message,
      isError, loading, registerExaminer
    }
  }
}
</script>

<style scoped>
.register-card {
  width: 100%;
  max-width: 480px;
  border: 0;
  border-radius: 14px;
}
</style>