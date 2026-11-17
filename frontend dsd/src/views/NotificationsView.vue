
<template>
  <div class="container py-4">
    <div class="d-flex justify-content-between mb-4">
      <h3>Notifications</h3>
      <button class="btn btn-outline-secondary" @click="goBack">
        Back to Dashboard
      </button>
    </div>

    <div class="card shadow-sm">
      <div class="card-body">
        <div class="row mb-3">
          <div class="col-md-8">
            <input
              v-model="search"
              class="form-control"
              placeholder="Search notifications..."
            />
          </div>
          <div class="col-md-4">
            <select v-model="filter" class="form-select">
              <option value="all">All Notifications</option>
              <option value="unread">Unread</option>
              <option value="read">Read</option>
            </select>
          </div>
        </div>

        <div v-if="loading" class="text-muted">Loading notifications...</div>
        <div v-else-if="error" class="alert alert-danger">{{ error }}</div>
        <div v-else-if="filteredNotifications.length === 0" class="alert alert-light">
          No notifications found.
        </div>

        <div
          v-for="item in filteredNotifications"
          :key="item.id"
          class="border rounded p-3 mb-2"
        >
          <div class="d-flex justify-content-between">
            <strong>{{ item.title || item.message }}</strong>
            <span
              class="badge"
              :class="item.is_read ? 'bg-secondary' : 'bg-primary'"
            >
              {{ item.is_read ? 'Read' : 'Unread' }}
            </span>
          </div>
          <p class="mb-1 mt-2">{{ item.message }}</p>
          <small class="text-muted">{{ item.created_at }}</small>

          <button
            v-if="!item.is_read"
            class="btn btn-sm btn-outline-primary d-block mt-2"
            @click="markRead(item.id)"
          >
            Mark as Read
          </button>
        </div>

        <button
          v-if="filteredNotifications.some(n => !n.is_read)"
          class="btn btn-primary mt-3"
          @click="markAllRead"
          :disabled="updating"
        >
          Mark All as Read
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'NotificationsView',

  data() {
    return {
      notifications: [],
      search: '',
      filter: 'all',
      loading: false,
      updating: false,
      error: ''
    }
  },

  computed: {
    role() {
      return this.$route.params.role
    },

    filteredNotifications() {
      return this.notifications.filter(item => {
        const text = `${item.title || ''} ${item.message || ''}`.toLowerCase()
        const matchesSearch = text.includes(this.search.toLowerCase())

        const matchesFilter =
          this.filter === 'all' ||
          (this.filter === 'read' && Boolean(item.is_read)) ||
          (this.filter === 'unread' && !item.is_read)

        return matchesSearch && matchesFilter
      })
    }
  },

  mounted() {
    this.loadNotifications()
  },

  methods: {
    async loadNotifications() {
      this.loading = true
      this.error = ''

      try {
        const response = await fetch(
          `http://localhost:5000/api/${this.role}/notifications`,
          { credentials: 'include' }
        )
        const result = await response.json()

        if (!response.ok) throw new Error(result.error || 'Unable to load notifications')

        this.notifications = Array.isArray(result)
          ? result
          : result.notifications || []
      } catch (err) {
        this.error = err.message
      } finally {
        this.loading = false
      }
    },

    async markRead(id) {
      await this.updateNotification(
        `/api/${this.role}/notifications/${id}/read`
      )
    },

    async markAllRead() {
      await this.updateNotification(
        `/api/${this.role}/notifications/read-all`
      )
    },

    async updateNotification(url) {
      this.updating = true
      this.error = ''

      try {
        const response = await fetch(`http://localhost:5000${url}`, {
          method: 'PUT',
          credentials: 'include'
        })
        const result = await response.json()

        if (!response.ok) throw new Error(result.error || 'Unable to update notification')

        await this.loadNotifications()
      } catch (err) {
        this.error = err.message
      } finally {
        this.updating = false
      }
    },

    goBack() {
      this.$router.push(`/${this.role}/dashboard`)
    }
  }
}
</script>
