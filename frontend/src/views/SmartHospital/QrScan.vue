<template>
  <v-container fluid class="sh-page sh-scan-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Field Operations</div>
        <h1 class="sh-title">QR Equipment Lookup</h1>
        <p class="sh-subtitle">Scan a biomedical equipment QR label or enter its code manually.</p>
      </div>
      <v-btn variant="outlined" prepend-icon="mdi-arrow-left" :to="{ name: 'QrTracking' }">Labels</v-btn>
    </div>

    <!-- Scanner card -->
    <v-card class="mb-4 overflow-hidden">
      <div class="sh-card-head">
        <div>
          <div class="sh-section-title">Scan a Label</div>
          <div class="sh-panel-caption">Camera, label photo or manual code entry</div>
        </div>
        <span class="sh-badge" :class="cameraActive ? 'sh-badge--success' : 'sh-badge--neutral'">
          <span class="sh-dot" :style="{ background: cameraActive ? 'var(--sh-success)' : 'var(--sh-text-subtle)' }" />
          {{ cameraActive ? 'Camera active' : 'Camera idle' }}
        </span>
      </div>

      <v-card-text class="pa-4">
        <div v-if="cameraActive" class="scanner-frame mb-4">
          <video ref="videoRef" autoplay playsinline muted />
          <div class="scanner-overlay" />
          <div class="scanner-hint">Align the QR label inside the frame</div>
        </div>

        <div v-else class="sh-scanner-idle">
          <div class="sh-scanner-icon"><v-icon icon="mdi-qrcode-scan" size="28" /></div>
          <div class="sh-empty-title">Ready to scan</div>
          <div class="sh-empty-copy">
            Use your device camera to scan a label, upload a label photo, or enter the QR code manually below.
          </div>
        </div>

        <v-alert v-if="cameraError" type="info" variant="tonal" density="compact" class="mb-4"
          prepend-icon="mdi-camera-off-outline">
          {{ cameraError }}
        </v-alert>

        <div class="sh-scan-controls">
          <v-text-field
            v-model="manualToken"
            label="QR code or label URL"
            placeholder="Paste QR code or scan URL"
            variant="outlined"
            density="comfortable"
            hide-details
            @keyup.enter="lookup(extractToken(manualToken))"
          />
          <div class="sh-scan-actions">
            <v-btn color="primary" :loading="loading" @click="lookup(extractToken(manualToken))">
              Look Up
            </v-btn>
            <v-btn variant="outlined" :prepend-icon="cameraActive ? 'mdi-camera-off' : 'mdi-camera'"
              @click="cameraActive ? stopCamera() : startCamera()">
              {{ cameraActive ? 'Stop' : 'Camera' }}
            </v-btn>
          </div>
        </div>

        <v-file-input
          label="Or upload a photo of a QR label"
          accept="image/*"
          prepend-icon="mdi-image-outline"
          density="compact"
          variant="outlined"
          hide-details
          class="mt-3"
          @change="scanImage"
        />
      </v-card-text>
    </v-card>

    <v-alert v-if="error" type="error" variant="tonal" class="mb-4" prepend-icon="mdi-alert-circle-outline">
      {{ error }}
    </v-alert>

    <!-- Equipment profile -->
    <v-card v-if="equipment" class="overflow-hidden">
      <div class="sh-profile-head pa-4">
        <div class="d-flex align-start gap-3 flex-wrap">
          <div class="sh-profile-icon"><v-icon icon="mdi-medical-bag" size="24" /></div>
          <div class="flex-grow-1" style="min-width: 180px;">
            <div class="sh-eyebrow">Equipment Profile</div>
            <div class="sh-title" style="font-size: 1.25rem;">{{ equipment.designation }}</div>
            <div class="d-flex flex-wrap gap-2 mt-2">
              <span class="sh-badge" :class="'sh-badge--' + statusBadge(equipment.status)">
                <span class="sh-dot" :style="{ background: statusDot(equipment.status) }" />
                {{ statusLabel(equipment.status) }}
              </span>
              <span class="sh-badge" :class="'sh-badge--' + calibrationBadge(equipment.calibration.status)">
                <v-icon icon="mdi-certificate-outline" size="12" />
                Calibration: {{ calibrationLabel(equipment.calibration.status) }}
              </span>
            </div>
          </div>
        </div>
      </div>

      <v-card-text class="pa-4">
        <div class="sh-section-title mb-3">Identification</div>
        <div class="sh-info-grid">
          <div class="sh-info-cell"><span class="sh-info-label">Reference</span><span class="sh-info-value">{{ equipment.reference || '—' }}</span></div>
          <div class="sh-info-cell"><span class="sh-info-label">Department</span><span class="sh-info-value">{{ equipment.department || '—' }}</span></div>
          <div class="sh-info-cell"><span class="sh-info-label">Location</span><span class="sh-info-value">{{ equipment.location || '—' }}</span></div>
          <div class="sh-info-cell"><span class="sh-info-label">Serial number</span><span class="sh-info-value">{{ equipment.serial_number || '—' }}</span></div>
          <div class="sh-info-cell"><span class="sh-info-label">Manufacturer</span><span class="sh-info-value">{{ equipment.manufacturer || '—' }}</span></div>
          <div class="sh-info-cell"><span class="sh-info-label">Model</span><span class="sh-info-value">{{ equipment.model || '—' }}</span></div>
          <div v-if="equipment.calibration.next_calibration_date" class="sh-info-cell">
            <span class="sh-info-label">Next calibration</span>
            <span class="sh-info-value">{{ equipment.calibration.next_calibration_date }}</span>
          </div>
        </div>
        <div v-if="equipment.profile_url" class="mt-3">
          <v-btn size="small" variant="tonal" :to="equipment.profile_url" prepend-icon="mdi-open-in-new">
            Open Full Equipment Profile
          </v-btn>
        </div>

        <div class="sh-section-divider" />
        <div class="sh-section-title mb-2">Upcoming Preventive Maintenance</div>
        <v-list v-if="equipment.upcoming_maintenance.length" density="compact" lines="one" class="sh-clean-list pa-0">
          <v-list-item v-for="(pm, i) in equipment.upcoming_maintenance" :key="i">
            <template #prepend>
              <v-icon :color="pm.is_overdue ? 'error' : 'primary'" icon="mdi-calendar-clock" size="18" class="mr-3" />
            </template>
            <v-list-item-title>{{ pm.plan_name }} — {{ pm.detail }}</v-list-item-title>
            <template #append>
              <span v-if="pm.is_overdue" class="sh-badge sh-badge--danger">Overdue</span>
            </template>
          </v-list-item>
        </v-list>
        <div v-else class="sh-empty sh-empty--compact">
          <div class="sh-empty-icon"><v-icon icon="mdi-calendar-check-outline" size="20" /></div>
          <div class="sh-empty-copy">No scheduled preventive maintenance found.</div>
        </div>

        <div class="sh-section-divider" />
        <div class="sh-section-title mb-3">Maintenance History</div>
        <div v-if="equipment.maintenance_history.restricted" class="sh-empty sh-empty--compact">
          <div class="sh-empty-icon"><v-icon icon="mdi-lock-outline" size="20" /></div>
          <div class="sh-empty-copy">History is restricted to authorized roles.</div>
        </div>
        <v-row v-else dense>
          <v-col cols="12" md="6">
            <div class="sh-history-label">INTERVENTION REQUESTS</div>
            <v-list v-if="equipment.maintenance_history.intervention_requests.length" density="compact"
              class="sh-clean-list pa-0">
              <v-list-item v-for="di in equipment.maintenance_history.intervention_requests" :key="'di' + di.id">
                <v-list-item-title class="text-body-2 font-weight-medium">
                  DI-{{ String(di.id).padStart(4, '0') }} — {{ di.name }}
                </v-list-item-title>
                <v-list-item-subtitle>{{ di.status }} · {{ formatDate(di.date) }}</v-list-item-subtitle>
              </v-list-item>
            </v-list>
            <div v-else class="sh-empty sh-empty--compact">
              <div class="sh-empty-copy">No intervention requests.</div>
            </div>
          </v-col>
          <v-col cols="12" md="6">
            <div class="sh-history-label">WORK ORDERS</div>
            <v-list v-if="equipment.maintenance_history.work_orders.length" density="compact"
              class="sh-clean-list pa-0">
              <v-list-item v-for="bt in equipment.maintenance_history.work_orders" :key="'bt' + bt.id">
                <v-list-item-title class="text-body-2 font-weight-medium">
                  WO-{{ String(bt.id).padStart(4, '0') }} — {{ bt.name }}
                </v-list-item-title>
                <v-list-item-subtitle>{{ bt.status }} · {{ formatDate(bt.date) }}</v-list-item-subtitle>
              </v-list-item>
            </v-list>
            <div v-else class="sh-empty sh-empty--compact">
              <div class="sh-empty-copy">No work orders.</div>
            </div>
          </v-col>
        </v-row>

        <!-- Breakdown report -->
        <template v-if="equipment.permissions.can_create_breakdown_request">
          <div class="sh-section-divider" />
          <div class="sh-section-title mb-3">Report a Breakdown</div>
          <div class="sh-breakdown-form pa-4">
            <v-row dense>
              <v-col cols="12" sm="4">
                <v-select
                  v-model="breakdown.statut_suppose"
                  label="Observed condition"
                  :items="conditionItems"
                  variant="outlined"
                  density="comfortable"
                />
              </v-col>
              <v-col cols="12" sm="8">
                <v-text-field
                  v-model="breakdown.commentaire"
                  label="Describe the fault"
                  variant="outlined"
                  density="comfortable"
                />
              </v-col>
              <v-col cols="12" class="d-flex justify-end">
                <v-btn color="warning" :loading="submitting" :disabled="!breakdown.commentaire.trim()"
                  prepend-icon="mdi-alert" @click="submitBreakdown">
                  Submit Breakdown Request
                </v-btn>
              </v-col>
            </v-row>
          </div>
        </template>
      </v-card-text>
    </v-card>

    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="5000">{{ snackbarMessage }}</v-snackbar>
  </v-container>
</template>

<script setup>
import { onBeforeUnmount, onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import { useApi } from '@/composables/useApi'
import { API_BASE_URL, EQUIPMENT_STATUS, EQUIPMENT_STATUS_COLORS } from '@/utils/constants'

const route = useRoute()
const api = useApi(API_BASE_URL)

const manualToken = ref('')
const equipment = ref(null)
const loading = ref(false)
const submitting = ref(false)
const error = ref('')
const cameraActive = ref(false)
const cameraError = ref('')
const videoRef = ref(null)
const snackbar = ref(false)
const snackbarMessage = ref('')
const snackbarColor = ref('success')

const breakdown = reactive({ commentaire: '', statut_suppose: 'DEGRADE' })
const conditionItems = Object.entries(EQUIPMENT_STATUS).map(([value, title]) => ({ value, title }))

let stream = null
let scanTimer = null
let detector = null

const statusBadge = (s) => ({
  EN_FONCTIONNEMENT: 'success',
  A_LARRET: 'danger',
  DEGRADE: 'warning',
  HORS_SERVICE: 'neutral',
}[s] || 'neutral')
const statusDot = (s) => ({ green: 'var(--sh-success)', red: 'var(--sh-danger)', orange: 'var(--sh-warning)' }[EQUIPMENT_STATUS_COLORS[s]] || 'var(--sh-text-subtle)')
const statusLabel = (s) => EQUIPMENT_STATUS[s] || s || 'Unknown'
const formatDate = (s) => (s ? new Date(s).toLocaleDateString('en-US') : '—')

function calibrationLabel(status) {
  return {
    valid: 'Valid', due_soon: 'Due soon', overdue: 'Overdue',
    certificate_on_file: 'Certificate on file', unknown: 'Not recorded',
  }[status] || status || 'Not recorded'
}
function calibrationBadge(status) {
  return {
    valid: 'success', due_soon: 'warning', overdue: 'danger',
    certificate_on_file: 'info', unknown: 'neutral',
  }[status] || 'neutral'
}

function extractToken(raw) {
  const value = String(raw || '').trim()
  try {
    const url = new URL(value)
    return url.searchParams.get('token') || value
  } catch {
    return value
  }
}

async function lookup(token) {
  error.value = ''
  if (!token) {
    error.value = 'Please scan or enter a valid QR code.'
    return
  }
  manualToken.value = token
  loading.value = true
  try {
    equipment.value = await api.get('smart-hospital/qr/lookup/', { token })
  } catch (err) {
    equipment.value = null
    error.value = err?.response?.data?.detail || 'Unable to load equipment from QR code.'
  } finally {
    loading.value = false
  }
}

async function submitBreakdown() {
  submitting.value = true
  error.value = ''
  try {
    const res = await api.post('smart-hospital/qr/breakdown-request/', {
      token: extractToken(manualToken.value),
      commentaire: breakdown.commentaire,
      statut_suppose: breakdown.statut_suppose,
    })
    breakdown.commentaire = ''
    snackbarColor.value = 'success'
    snackbarMessage.value = `Breakdown request ${res.number} submitted.`
    snackbar.value = true
    await lookup(extractToken(manualToken.value))
  } catch (err) {
    const d = err?.response?.data
    error.value = d?.detail || d?.commentaire?.[0] || 'Unable to submit breakdown request.'
  } finally {
    submitting.value = false
  }
}

async function startCamera() {
  cameraError.value = ''
  if (!('BarcodeDetector' in window)) {
    cameraError.value = 'Live camera QR detection is not supported in this browser. Use manual code entry or upload a photo.'
    return
  }
  try {
    detector = new window.BarcodeDetector({ formats: ['qr_code'] })
    stream = await navigator.mediaDevices.getUserMedia({ video: { facingMode: 'environment' } })
    cameraActive.value = true
    await new Promise((r) => setTimeout(r, 150))
    if (videoRef.value) {
      videoRef.value.srcObject = stream
      await videoRef.value.play()
    }
    scanTimer = setInterval(async () => {
      if (!videoRef.value || videoRef.value.readyState < 2) return
      try {
        const codes = await detector.detect(videoRef.value)
        if (codes.length) {
          const token = extractToken(codes[0].rawValue)
          stopCamera()
          await lookup(token)
        }
      } catch { /* ignore transient detection errors */ }
    }, 500)
  } catch {
    cameraError.value = 'Camera access unavailable or denied. Paste the QR code or upload a label image instead.'
    stopCamera()
  }
}

function stopCamera() {
  if (scanTimer) clearInterval(scanTimer)
  scanTimer = null
  if (stream) stream.getTracks().forEach((t) => t.stop())
  stream = null
  cameraActive.value = false
}

async function scanImage(event) {
  const file = Array.isArray(event) ? event[0] : event?.target?.files?.[0]
  if (!file) return
  if (!('BarcodeDetector' in window)) {
    error.value = 'Image QR detection is not supported in this browser. Paste the QR code manually.'
    return
  }
  try {
    const det = new window.BarcodeDetector({ formats: ['qr_code'] })
    const bitmap = await createImageBitmap(file)
    const codes = await det.detect(bitmap)
    bitmap.close()
    if (codes.length) await lookup(extractToken(codes[0].rawValue))
    else error.value = 'No QR code detected in the selected image.'
  } catch {
    error.value = 'Unable to read QR code from the image.'
  }
}

onMounted(() => {
  if (route.query.token) {
    manualToken.value = String(route.query.token)
    lookup(String(route.query.token))
  }
})
onBeforeUnmount(stopCamera)
</script>

<style scoped>
.sh-scan-page { max-width: 860px; }
.sh-card-head {
  display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap;
  gap: 12px; padding: 16px 20px; border-bottom: 1px solid var(--sh-border);
}
.sh-panel-caption { font-size: 0.73rem; color: var(--sh-text-subtle); margin-top: 3px; }

.sh-scanner-idle { text-align: center; padding: 24px 12px 20px; }
.sh-scanner-icon {
  width: 60px; height: 60px; border-radius: 16px; margin: 0 auto 12px;
  display: grid; place-items: center;
  background: linear-gradient(135deg, var(--sh-primary-soft), rgba(6, 182, 212, 0.12));
  color: var(--sh-primary);
}
.sh-scan-controls { display: grid; grid-template-columns: 1fr; gap: 10px; align-items: center; }
.sh-scan-actions { display: flex; gap: 8px; }
.sh-scan-actions .v-btn { flex: 1; }

.scanner-frame {
  position: relative; max-width: 480px; margin: 0 auto;
  border-radius: var(--sh-radius); overflow: hidden; background: var(--sh-navy);
}
.scanner-frame video { display: block; width: 100%; }
.scanner-overlay {
  position: absolute; inset: 12%;
  border: 2px solid rgba(45, 212, 191, 0.9);
  border-radius: 12px; pointer-events: none;
  box-shadow: 0 0 0 999px rgba(11, 31, 58, 0.38);
}
.scanner-overlay::before {
  content: ''; position: absolute; left: 6%; right: 6%; top: 0; height: 2px;
  background: #2dd4bf; box-shadow: 0 0 10px #2dd4bf;
  animation: sh-scan-line 2s ease-in-out infinite;
}
.scanner-hint {
  position: absolute; left: 50%; bottom: 10px; transform: translateX(-50%);
  padding: 5px 10px; border-radius: 6px; white-space: nowrap;
  background: rgba(11, 31, 58, 0.78); color: #e2e8f0; font-size: 0.72rem; font-weight: 600;
}
@keyframes sh-scan-line {
  0%, 100% { top: 0; }
  50% { top: calc(100% - 2px); }
}

.sh-profile-head { background: var(--sh-surface-subtle); border-bottom: 1px solid var(--sh-border); }
.sh-profile-icon {
  width: 44px; height: 44px; border-radius: 12px; flex: none;
  display: grid; place-items: center;
  background: var(--sh-primary-soft); color: var(--sh-primary);
}
.sh-info-grid {
  display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 10px;
}
.sh-info-cell {
  padding: 11px 14px; border: 1px solid var(--sh-border);
  border-radius: var(--sh-radius-sm); background: var(--sh-surface-subtle);
  display: flex; flex-direction: column; gap: 4px; min-width: 0;
}
.sh-info-label {
  font-size: 0.66rem; font-weight: 700; text-transform: uppercase;
  letter-spacing: 0.07em; color: var(--sh-text-subtle);
}
.sh-info-value { font-size: 0.85rem; font-weight: 600; color: var(--sh-text); word-break: break-word; }

.sh-section-divider { height: 1px; background: var(--sh-border); margin: 22px 0; }
.sh-history-label {
  font-size: 0.66rem; font-weight: 700; letter-spacing: 0.09em;
  color: var(--sh-text-subtle); margin-bottom: 8px;
}
.sh-clean-list :deep(.v-list-item) { border-bottom: 1px solid var(--sh-border); padding: 8px 4px; }
.sh-clean-list :deep(.v-list-item:last-child) { border-bottom: none; }
.sh-breakdown-form {
  border: 1px solid var(--sh-border); border-radius: var(--sh-radius-sm);
  background: var(--sh-surface-subtle);
}
.sh-empty-title { font-size: 0.88rem; font-weight: 600; color: var(--sh-text); }
.sh-empty-copy { font-size: 0.78rem; color: var(--sh-text-muted); line-height: 1.45; }
.sh-empty--compact { padding: 20px 16px; gap: 4px; }

@media (min-width: 600px) {
  .sh-scan-controls { grid-template-columns: minmax(0, 1fr) auto; }
  .sh-scan-actions .v-btn { flex: none; }
}
@media (max-width: 599px) {
  .sh-page-header { margin-bottom: 16px; }
  .sh-title { font-size: 1.3rem; }
}
</style>
