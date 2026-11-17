
<template>
  <div class="login-page container-fluid min-vh-100 d-flex align-items-center justify-content-center">
    <div class="row login-wrapper shadow-lg overflow-hidden">

      <div class="col-md-5 login-intro d-flex flex-column justify-content-center p-5">
        <h1>ExamPortal</h1>
        <h4>Examination Management System</h4>
        <p class="mt-3">
          Manage examinations, schedules, bookings and evaluations
          through one platform.
        </p>
      </div>

      <div class="col-md-7 bg-white p-4 p-md-5">
        <h2 class="fw-bold mb-2">Welcome Back</h2>
        <p class="text-muted mb-4">Sign in to continue</p>

        <form @submit.prevent="login">

          <div class="mb-3">
            <label class="form-label">Login As</label>
            <select v-model="role" class="form-select" required>
              <option value="">Select your role</option>
              <option value="admin">Admin</option>
              <option value="student">Student</option>
              <option value="examiner">Examiner</option>
            </select>
          </div>

          <div class="mb-3">
            <label class="form-label">Email Address</label>
            <input
              v-model.trim="email"
              type="email"
              class="form-control"
              placeholder="Enter your email"
              required
            >
          </div>

          <div class="mb-4">
            <label class="form-label">Password</label>
            <input
              v-model="password"
              type="password"
              class="form-control"
              placeholder="Enter your password"
              required
            >
          </div>

          <div v-if="message" class="alert alert-danger">
            {{ message }}
          </div>

          <div v-if="successMessage" class="alert alert-success">
            {{ successMessage }}
          </div>

          <button
            type="submit"
            class="btn btn-primary w-100 py-2"
            :disabled="loading"
          >
            {{ loading ? 'Signing in...' : 'Login' }}
          </button>

        </form>

        <hr class="my-4">

        <div class="text-center">
          <p class="mb-2">
            New student?
            <router-link to="/student/register">
              Register here
            </router-link>
          </p>

          <p>
            New examiner?
            <router-link to="/examiner/register">
              Register here
            </router-link>
          </p>
        </div>
      </div>

    </div>
  </div>
</template>

<script>
import { ref } from 'vue'
import { useRouter } from 'vue-router'

export default {
  setup() {
    const router = useRouter()

    const role = ref('')
    const email = ref('')
    const password = ref('')
    const message = ref('')
    const successMessage = ref('')
    const loading = ref(false)

    const login = async () => {
      message.value = ''
      successMessage.value = ''

      if (!role.value) {
        message.value = 'Please select your role.'
        return
      }

      const endpoints = {
        admin: '/api/admin/login',
        student: '/api/student/login',
        examiner: '/api/examiner/login'
      }

      const dashboards = {
        admin: '/admin/dashboard',
        student: '/student/dashboard',
        examiner: '/examiner/dashboard'
      }

      loading.value = true

      try {
        const response = await fetch(
          'http://localhost:5000' + endpoints[role.value],
          {
            method: 'POST',
            headers: {
              'Content-Type': 'application/json'
            },
            credentials: 'include',
            body: JSON.stringify({
              email: email.value,
              password: password.value
            })
          }
        )

        const result = await response.json()

        if (!response.ok) {
          message.value = result.error || 'Login failed. Please try again.'
          return
        }

        successMessage.value = result.message || 'Login successful.'

        await router.push(dashboards[role.value])

      } catch (error) {
        message.value = 'Unable to connect to the server. Please try again.'
        console.error('Login error:', error)
      } finally {
        loading.value = false
      }
    }

    return {
      role,
      email,
      password,
      message,
      successMessage,
      loading,
      login
    }
  }
}
</script>

<style scoped>
.login-page {
  background: #edf1f7;
  padding: 25px;
}

.login-wrapper {
  width: 100%;
  max-width: 950px;
  border-radius: 16px;
  background: white;
}

.login-intro {
  background: linear-gradient(145deg, #172554, #2563a6);
  color: white;
  min-height: 450px;
}

.login-intro h1 {
  font-size: 38px;
  font-weight: 700;
}

.login-intro p {
  line-height: 1.8;
}

.form-control,
.form-select {
  padding: 11px;
}

.btn-primary {
  background-color: #244f91;
  border-color: #244f91;
}

@media (max-width: 767px) {
  .login-intro {
    min-height: 220px;
    padding: 30px !important;
  }
}
</style>
