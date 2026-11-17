
<template>
  <div class="rubric-management">
    <div class="d-flex justify-content-between align-items-center mb-4">
      <div>
        <h3>Examination Rubric Management</h3>
        <p class="text-muted mb-0">
          Create and manage evaluation criteria for examinations.
        </p>
      </div>

      <button class="btn btn-primary" @click="openCreateForm">
        + Create Rubric
      </button>
    </div>

    <div v-if="error" class="alert alert-danger">{{ error }}</div>
    <div v-if="success" class="alert alert-success">{{ success }}</div>

    <!-- SUMMARY -->
    <div class="row mb-4">
      <div class="col-md-4">
        <div class="card p-3">
          <h6 class="text-muted">Total Rubrics</h6>
          <h3>{{ groupedRubrics.length }}</h3>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card p-3">
          <h6 class="text-muted">Examinations</h6>
          <h3>{{ examinations.length }}</h3>
        </div>
      </div>

      <div class="col-md-4">
        <div class="card p-3">
          <h6 class="text-muted">Total Criteria</h6>
          <h3>{{ rubrics.length }}</h3>
        </div>
      </div>
    </div>

    <!-- RUBRIC FORM -->
    <div v-if="showForm" class="card p-4 mb-4">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h5>{{ editingId ? "Edit Rubric" : "Create New Rubric" }}</h5>

        <button class="btn btn-sm btn-outline-secondary" @click="closeForm">
          Close
        </button>
      </div>

      <div class="mb-3">
        <label class="form-label">Select Examination</label>

        <select
          v-model="form.examination_id"
          class="form-select"
          :disabled="!!editingId"
        >
          <option value="">Choose an examination</option>

          <option
            v-for="exam in examinations"
            :key="exam.id"
            :value="String(exam.id)"
          >
            {{ exam.name }}
          </option>
        </select>
      </div>

      <div class="d-flex justify-content-between align-items-center mb-3">
        <h6>Evaluation Criteria</h6>

        <button class="btn btn-sm btn-outline-primary" @click="addCriterion">
          + Add Criterion
        </button>
      </div>

      <div
        v-for="(criterion, index) in form.criteria"
        :key="criterion.id || index"
        class="border rounded p-3 mb-3"
      >
        <div class="d-flex justify-content-between mb-2">
          <strong>Criterion {{ index + 1 }}</strong>

          <button
            class="btn btn-sm btn-outline-danger"
            @click="removeCriterion(index)"
            :disabled="form.criteria.length === 1"
          >
            Remove
          </button>
        </div>

        <div class="row">
          <div class="col-md-4 mb-2">
            <label class="form-label">Criterion Name</label>

            <input
              v-model="criterion.name"
              type="text"
              class="form-control"
              placeholder="e.g. Concept Understanding"
            />
          </div>

          <div class="col-md-3 mb-2">
            <label class="form-label">Maximum Marks</label>

            <input
              v-model.number="criterion.max_marks"
              type="number"
              min="1"
              step="1"
              class="form-control"
              placeholder="Maximum marks"
            />
          </div>

          <div class="col-md-3 mb-2">
            <label class="form-label">Weightage (%)</label>

            <input
              v-model.number="criterion.weightage"
              type="number"
              min="0"
              step="any"
              class="form-control"
              placeholder="Weightage"
            />
          </div>

          <div class="col-md-12 mb-2">
            <label class="form-label">Description</label>

            <textarea
              v-model="criterion.description"
              class="form-control"
              rows="2"
              placeholder="Describe how this criterion will be evaluated"
            ></textarea>
          </div>
        </div>
      </div>

      <div class="alert alert-info">
        <strong>Total Rubric Marks: {{ totalMarks }}</strong>
      </div>

      <div class="d-flex gap-2">
        <button
          class="btn btn-primary"
          @click="saveRubric"
          :disabled="saving"
        >
          {{ saving ? "Saving..." : editingId ? "Update Rubric" : "Save Rubric" }}
        </button>

        <button class="btn btn-secondary" @click="closeForm">
          Cancel
        </button>
      </div>
    </div>

    <!-- RUBRIC LIST -->
    <div class="card p-3">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h5>All Examination Rubrics</h5>

        <input
          v-model="searchQuery"
          type="text"
          class="form-control"
          style="max-width: 260px"
          placeholder="Search examination..."
        />
      </div>

      <div v-if="loading" class="text-center p-4">
        Loading rubrics...
      </div>

      <div v-else-if="filteredRubrics.length === 0" class="text-center p-4">
        No examination rubrics found.
      </div>

      <div v-else class="table-responsive">
        <table class="table table-hover align-middle">
          <thead>
            <tr>
              <th>#</th>
              <th>Examination</th>
              <th>Number of Criteria</th>
              <th>Total Marks</th>
              <th>Actions</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="(rubric, index) in filteredRubrics"
              :key="rubric.examination_id"
            >
              <td>{{ index + 1 }}</td>

              <td>{{ examinationName(rubric.examination_id) }}</td>

              <td>{{ rubric.criteria.length }}</td>

              <td>{{ rubricTotal(rubric) }}</td>

              <td>
                <div class="d-flex gap-2 flex-wrap">
                  <button
                    class="btn btn-sm btn-outline-info"
                    @click="viewRubric(rubric)"
                  >
                    View
                  </button>

                  <button
                    class="btn btn-sm btn-outline-primary"
                    @click="editRubric(rubric)"
                  >
                    Edit
                  </button>

                  <button
                    class="btn btn-sm btn-outline-danger"
                    @click="deleteRubric(rubric)"
                  >
                    Delete
                  </button>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- VIEW DETAILS -->
    <div v-if="selectedRubric" class="card p-4 mt-4">
      <div class="d-flex justify-content-between align-items-center mb-3">
        <h5>Rubric Details</h5>

        <button
          class="btn btn-sm btn-outline-secondary"
          @click="selectedRubric = null"
        >
          Close
        </button>
      </div>

      <p>
        <strong>Examination:</strong>
        {{ examinationName(selectedRubric.examination_id) }}
      </p>

      <div class="table-responsive">
        <table class="table table-bordered">
          <thead>
            <tr>
              <th>Criterion</th>
              <th>Description</th>
              <th>Maximum Marks</th>
              <th>Weightage (%)</th>
            </tr>
          </thead>

          <tbody>
            <tr
              v-for="criterion in selectedRubric.criteria"
              :key="criterion.id"
            >
              <td>{{ criterion.name }}</td>
              <td>{{ criterion.description }}</td>
              <td>{{ criterion.max_marks }}</td>
              <td>{{ criterion.weightage }}</td>
            </tr>
          </tbody>

          <tfoot>
            <tr>
              <th colspan="2">Total</th>
              <th>{{ rubricTotal(selectedRubric) }}</th>
              <th>
                {{ weightageTotal(selectedRubric) }}%
              </th>
            </tr>
          </tfoot>
        </table>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: "RubricManagement",

  data() {
    return {
      rubrics: [],
      examinations: [],
      loading: false,
      saving: false,
      showForm: false,
      editingId: null,
      originalCriterionIds: [],
      selectedRubric: null,
      searchQuery: "",
      error: "",
      success: "",

      form: {
        examination_id: "",
        criteria: [
          {
            id: null,
            name: "",
            description: "",
            max_marks: 0,
            weightage: 0
          }
        ]
      }
    };
  },

  computed: {
    totalMarks() {
      return this.form.criteria.reduce(
        (total, item) => total + (Number(item.max_marks) || 0),
        0
      );
    },

    groupedRubrics() {
      const groups = {};

      this.rubrics.forEach((item) => {
        const key = String(item.examination_id);

        if (!groups[key]) {
          groups[key] = {
            examination_id: item.examination_id,
            criteria: []
          };
        }

        groups[key].criteria.push({
          id: item.id,
          name: item.criterion_name,
          description: item.description || "",
          max_marks: Number(item.max_marks) || 0,
          weightage: Number(item.weightage) || 0
        });
      });

      return Object.values(groups);
    },

    filteredRubrics() {
      const query = this.searchQuery.toLowerCase();

      return this.groupedRubrics.filter((rubric) =>
        this.examinationName(rubric.examination_id)
          .toLowerCase()
          .includes(query)
      );
    }
  },

  mounted() {
    this.loadExaminations();
    this.loadRubrics();
  },

  methods: {
    async apiRequest(url, options = {}) {
      const response = await fetch(
        `http://localhost:5000/api/admin${url}`,
        {
          credentials: "include",
          ...options,
          headers: {
            "Content-Type": "application/json",
            ...(options.headers || {})
          }
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(
          result.error || result.message || "Request failed"
        );
      }

      return result;
    },

    async loadExaminations() {
      try {
        const result = await this.apiRequest("/examinations");
        this.examinations = result.examinations || [];
      } catch (err) {
        this.error = "Could not load examinations: " + err.message;
      }
    },

    async loadRubrics() {
      this.loading = true;
      this.error = "";

      try {
        const result = await this.apiRequest("/rubrics");
        this.rubrics = result.rubrics || [];
      } catch (err) {
        this.error = "Could not load rubrics: " + err.message;
      } finally {
        this.loading = false;
      }
    },

    examinationName(examinationId) {
      const exam = this.examinations.find(
        (item) => String(item.id) === String(examinationId)
      );

      return exam ? exam.name : "Unknown examination";
    },

    rubricTotal(rubric) {
      return rubric.criteria.reduce(
        (total, item) => total + (Number(item.max_marks) || 0),
        0
      );
    },

    weightageTotal(rubric) {
      return rubric.criteria.reduce(
        (total, item) => total + (Number(item.weightage) || 0),
        0
      );
    },

    openCreateForm() {
      this.error = "";
      this.success = "";
      this.editingId = null;
      this.originalCriterionIds = [];
      this.selectedRubric = null;

      this.form = {
        examination_id: "",
        criteria: [
          {
            id: null,
            name: "",
            description: "",
            max_marks: 0,
            weightage: 0
          }
        ]
      };

      this.showForm = true;
    },

    closeForm() {
      this.showForm = false;
      this.editingId = null;
      this.originalCriterionIds = [];
    },

    addCriterion() {
      this.form.criteria.push({
        id: null,
        name: "",
        description: "",
        max_marks: 0,
        weightage: 0
      });
    },

    removeCriterion(index) {
      if (this.form.criteria.length > 1) {
        this.form.criteria.splice(index, 1);
      }
    },

    async saveRubric() {
      this.error = "";
      this.success = "";

      if (!this.form.examination_id) {
        this.error = "Please select an examination.";
        return;
      }

      for (const item of this.form.criteria) {
        if (!item.name || !item.name.trim()) {
          this.error = "Please enter a name for every criterion.";
          return;
        }

        if (
          !Number.isInteger(Number(item.max_marks)) ||
          Number(item.max_marks) <= 0
        ) {
          this.error = "Maximum marks must be a positive whole number.";
          return;
        }

        if (
          item.weightage === "" ||
          item.weightage === null ||
          item.weightage === undefined ||
          !Number.isFinite(Number(item.weightage)) ||
          Number(item.weightage) < 0
        ) {
          this.error = "Please enter valid weightage for every criterion.";
          return;
        }
      }

      this.saving = true;

      try {
        const examinationId = Number(this.form.examination_id);

        // Save each criterion as an individual database record.
        for (const item of this.form.criteria) {
          const payload = {
            examination_id: examinationId,
            criterion_name: item.name.trim(),
            max_marks: Number(item.max_marks),
            weightage: Number(item.weightage),
            description: item.description.trim()
          };

          if (item.id) {
            await this.apiRequest(
              `/examination_rubric/${item.id}`,
              {
                method: "PUT",
                body: JSON.stringify(payload)
              }
            );
          } else {
            await this.apiRequest("/examination_rubric", {
              method: "POST",
              body: JSON.stringify(payload)
            });
          }
        }

        // Delete previously existing criteria removed from the form.
        const currentIds = this.form.criteria
          .filter((item) => item.id)
          .map((item) => Number(item.id));

        const removedIds = this.originalCriterionIds.filter(
          (id) => !currentIds.includes(Number(id))
        );

        for (const id of removedIds) {
          await this.apiRequest(`/examination_rubric/${id}`, {
            method: "DELETE"
          });
        }

        this.success = this.editingId
          ? "Rubric updated successfully."
          : "Rubric created successfully.";

        this.closeForm();
        await this.loadRubrics();
      } catch (err) {
        this.error = "Could not save rubric: " + err.message;
        await this.loadRubrics();
      } finally {
        this.saving = false;
      }
    },

    async viewRubric(rubric) {
      this.error = "";

      try {
        const details = await Promise.all(
          rubric.criteria.map((criterion) =>
            this.apiRequest(`/rubrics/${criterion.id}`)
          )
        );

        this.selectedRubric = {
          examination_id: rubric.examination_id,
          criteria: details.map((result) => ({
            id: result.rubric.id,
            name: result.rubric.criterion_name,
            description: result.rubric.description || "",
            max_marks: Number(result.rubric.max_marks) || 0,
            weightage: Number(result.rubric.weightage) || 0
          }))
        };

        this.showForm = false;
      } catch (err) {
        this.error = "Could not load rubric details: " + err.message;
      }
    },

    editRubric(rubric) {
      this.error = "";
      this.success = "";
      this.selectedRubric = null;

      this.editingId = rubric.criteria[0]?.id || null;

      this.originalCriterionIds = rubric.criteria.map(
        (item) => Number(item.id)
      );

      this.form = {
        examination_id: String(rubric.examination_id),

        criteria: rubric.criteria.map((item) => ({
          id: item.id,
          name: item.name,
          description: item.description,
          max_marks: item.max_marks,
          weightage: item.weightage
        }))
      };

      this.showForm = true;
    },

    async deleteRubric(rubric) {
      if (
        !confirm(
          "Are you sure you want to delete all criteria for this examination?"
        )
      ) {
        return;
      }

      this.error = "";
      this.success = "";

      try {
        for (const criterion of rubric.criteria) {
          await this.apiRequest(
            `/examination_rubric/${criterion.id}`,
            {
              method: "DELETE"
            }
          );
        }

        this.success = "Rubric deleted successfully.";
        this.selectedRubric = null;

        await this.loadRubrics();
      } catch (err) {
        this.error = "Could not delete rubric: " + err.message;
        await this.loadRubrics();
      }
    }
  }
};
</script>
