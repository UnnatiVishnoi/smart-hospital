<template>
  <v-container fluid class="sh-page pa-0">
    <div class="sh-page-header">
      <div>
        <div class="sh-eyebrow">Knowledge &amp; Assistance</div>
        <h1 class="sh-title">AI Maintenance Assistant</h1>
        <p class="sh-subtitle">
          Ask about registered biomedical equipment, failure history, maintenance due dates,
          repair costs, and uploaded manuals. Answers include source references.
        </p>
      </div>
      <div class="d-flex flex-wrap align-center gap-2">
        <span class="sh-badge" :class="status.configured ? 'sh-badge--success' : 'sh-badge--info'">
          <span class="sh-dot" :style="{ background: status.configured ? 'var(--sh-success)' : 'var(--sh-cyan)' }" />
          {{ status.configured ? 'AI provider: ' + status.model : 'Offline deterministic mode' }}
        </span>
        <v-btn variant="outlined" prepend-icon="mdi-refresh" :loading="indexing" @click="reindex">
          Index Documents
        </v-btn>
      </div>
    </div>

    <div class="sh-disclaimer d-flex align-start gap-2 mb-4">
      <v-icon icon="mdi-shield-alert-outline" size="18" class="mt-1" />
      <span>Maintenance information only — no patient diagnosis and no independent approval of equipment safety.</span>
    </div>

    <div class="sh-ai-workspace">
      <!-- Conversation history -->
      <aside class="v-card sh-conv-panel d-flex flex-column">
        <div class="sh-panel-head">
          <div>
            <div class="sh-section-title">Conversations</div>
            <div class="sh-panel-caption">{{ conversations.length }} saved</div>
          </div>
          <v-btn size="small" variant="tonal" prepend-icon="mdi-plus" title="New conversation" @click="newConversation">
            New chat
          </v-btn>
        </div>
        <div class="sh-conv-list">
          <button
            v-for="c in conversations"
            :key="c.id"
            type="button"
            class="sh-conv-item"
            :class="{ 'sh-conv-item--active': c.id === conversationId }"
            @click="openConversation(c.id)"
          >
            <v-icon icon="mdi-chat-outline" size="16" class="sh-conv-icon" />
            <span class="sh-conv-copy">
              <span class="sh-conv-title">{{ c.title }}</span>
              <span class="sh-conv-date">{{ formatDate(c.updated_at) }}</span>
            </span>
          </button>
          <div v-if="!conversations.length" class="sh-empty sh-empty--compact">
            <div class="sh-empty-icon"><v-icon icon="mdi-chat-plus-outline" size="22" /></div>
            <div class="sh-empty-title">No conversations yet</div>
            <div class="sh-empty-copy">Start a new chat to ask a maintenance question.</div>
          </div>
        </div>
      </aside>

      <!-- Chat panel -->
      <section class="v-card sh-chat-panel d-flex flex-column">
        <div class="sh-chat-head">
          <div class="d-flex align-center gap-3">
            <div class="sh-ai-avatar"><v-icon icon="mdi-robot-outline" size="20" /></div>
            <div>
              <div class="sh-section-title">Assistant workspace</div>
              <div class="sh-panel-caption">Answers include source references</div>
            </div>
          </div>
          <span class="sh-badge sh-badge--neutral">{{ status.configured ? 'Provider configured' : 'Offline mode' }}</span>
        </div>

        <div ref="scrollRef" class="sh-chat-scroll">
          <div v-if="!messages.length" class="sh-welcome">
            <div class="sh-welcome-icon"><v-icon icon="mdi-robot-outline" size="30" /></div>
            <div class="sh-welcome-title">How can I help with maintenance?</div>
            <div class="sh-welcome-copy">Try one of these questions to get started:</div>
            <div class="sh-suggestion-label">SUGGESTED QUESTIONS</div>
            <div class="d-flex flex-wrap justify-center gap-2">
              <button
                v-for="q in suggestedQuestions"
                :key="q"
                type="button"
                class="sh-suggestion"
                @click="ask(q)"
              >
                <v-icon icon="mdi-lightbulb-outline" size="14" />
                <span>{{ q }}</span>
              </button>
            </div>
          </div>

          <div v-for="(m, idx) in messages" :key="m.id || m.created_at || idx" class="sh-msg" :class="'sh-msg--' + m.role">
            <div v-if="m.role !== 'user'" class="sh-msg-avatar"><v-icon icon="mdi-robot-outline" size="16" /></div>
            <div class="sh-msg-body">
              <div class="sh-msg-meta">
                <span>{{ m.role === 'user' ? 'You' : 'Assistant' }}</span>
                <span v-if="m.role === 'assistant' && m.provider" class="sh-msg-provider">{{ m.provider }}</span>
              </div>
              <div class="sh-bubble" :class="m.role === 'user' ? 'sh-bubble--user' : 'sh-bubble--assistant'">
                {{ m.content }}
              </div>
              <div v-if="m.role === 'assistant' && m.citations && m.citations.length" class="sh-citations">
                <span class="sh-citations-label">Sources</span>
                <button
                  v-for="(c, i) in m.citations"
                  :key="i"
                  type="button"
                  class="sh-citation"
                  :title="c.url ? 'Open source' : c.label"
                  @click="openCitation(c)"
                >
                  <v-icon :icon="c.type === 'document' ? 'mdi-file-document-outline' : 'mdi-medical-bag'" size="14" />
                  <span>{{ c.label }}</span>
                  <v-icon v-if="c.url" icon="mdi-open-in-new" size="12" />
                </button>
              </div>
            </div>
          </div>

          <div v-if="loading" class="sh-typing">
            <div class="sh-typing-dots"><span /><span /><span /></div>
            <span>Analyzing maintenance records…</span>
          </div>
        </div>

        <div class="sh-composer">
          <v-alert v-if="error" type="error" variant="tonal" density="compact" class="mb-3"
            prepend-icon="mdi-alert-circle-outline">
            {{ error }}
          </v-alert>
          <div class="sh-composer-eq">
            <v-autocomplete
              v-model="equipmentId"
              :items="equipmentOptions"
              label="Focus equipment (optional)"
              item-title="designation"
              item-value="id"
              density="compact"
              variant="outlined"
              clearable
              hide-details
            />
          </div>
          <div class="d-flex align-center gap-2 mt-3">
            <v-text-field
              v-model="question"
              label="Ask a maintenance question"
              variant="outlined"
              density="compact"
              hide-details
              placeholder="e.g. Which equipment has repeated failures?"
              @keyup.enter="send"
            />
            <v-btn color="primary" :loading="loading" :disabled="!question.trim()" prepend-icon="mdi-send" @click="send">
              Send
            </v-btn>
          </div>
        </div>
      </section>
    </div>

    <v-snackbar v-model="snackbar" :color="snackbarColor" timeout="4000">{{ snackbarMessage }}</v-snackbar>
  </v-container>
</template>

<script setup>
import { nextTick, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useApi } from '@/composables/useApi'
import { fetchAllPages } from '@/utils/paginatedApi'
import { API_BASE_URL } from '@/utils/constants'

const router = useRouter()
const api = useApi(API_BASE_URL)

const status = ref({ configured: false, model: 'deterministic-fallback-v1' })
const conversations = ref([])
const conversationId = ref(null)
const messages = ref([])
const question = ref('')
const equipmentId = ref(null)
const equipmentOptions = ref([])
const loading = ref(false)
const indexing = ref(false)
const error = ref('')
const scrollRef = ref(null)
const snackbar = ref(false)
const snackbarMessage = ref('')
const snackbarColor = ref('success')

const suggestedQuestions = [
  'List registered equipment and their status',
  'Which equipment has repeated failures?',
  'Show overdue and upcoming preventive maintenance',
  'What are the documented repair costs?',
  'Search manuals for calibration procedures',
]

const formatDate = (s) => (s ? new Date(s).toLocaleDateString('en-US') : '')

async function loadInitial() {
  try {
    const [st, convs, eqs] = await Promise.all([
      api.get('smart-hospital/assistant/status/'),
      api.get('smart-hospital/assistant/conversations/'),
      fetchAllPages(api, 'equipements/'),
    ])
    status.value = st
    conversations.value = convs.results || []
    equipmentOptions.value = eqs.map((e) => ({ id: e.id, designation: e.designation }))
  } catch (err) {
    error.value = err?.response?.data?.detail || 'Unable to initialize assistant.'
  }
}

async function newConversation() {
  conversationId.value = null
  messages.value = []
  error.value = ''
}

async function openConversation(id) {
  conversationId.value = id
  error.value = ''
  try {
    const res = await api.get(`smart-hospital/assistant/conversations/${id}/messages/`)
    messages.value = res.results || []
    await scrollToBottom()
  } catch {
    error.value = 'Unable to load conversation history.'
  }
}

async function ask(text) {
  question.value = text
  await send()
}

async function send() {
  const text = question.value.trim()
  if (!text || loading.value) return
  error.value = ''
  loading.value = true
  messages.value.push({ role: 'user', content: text, created_at: new Date().toISOString() })
  question.value = ''
  await scrollToBottom()
  try {
    const res = await api.post('smart-hospital/assistant/query/', {
      question: text,
      conversation_id: conversationId.value,
      equipment_id: equipmentId.value || null,
    })
    conversationId.value = res.conversation_id
    messages.value.push({
      role: 'assistant',
      content: res.answer,
      citations: res.citations || [],
      provider: res.provider === 'offline' ? 'Offline fallback' : res.provider,
      created_at: new Date().toISOString(),
    })
    const convs = await api.get('smart-hospital/assistant/conversations/')
    conversations.value = convs.results || []
  } catch (err) {
    const d = err?.response?.data
    error.value = d?.detail || 'Unable to get an answer. Please try again.'
  } finally {
    loading.value = false
    await scrollToBottom()
  }
}

async function reindex() {
  indexing.value = true
  try {
    const res = await api.post('smart-hospital/assistant/index-documents/')
    snackbarColor.value = 'success'
    snackbarMessage.value = `Indexed ${res.indexed} of ${res.documents_seen} documents.`
  } catch {
    snackbarColor.value = 'error'
    snackbarMessage.value = 'Document indexing failed.'
  } finally {
    indexing.value = false
    snackbar.value = true
  }
}

function openCitation(citation) {
  if (citation.type === 'document' && citation.url) {
    window.open(citation.url, '_blank')
  } else if (citation.type === 'equipment' && citation.url) {
    router.push(citation.url)
  }
}

async function scrollToBottom() {
  await nextTick()
  const el = scrollRef.value?.$el || scrollRef.value
  if (el) el.scrollTop = el.scrollHeight
}

onMounted(loadInitial)
</script>

<style scoped>
.sh-disclaimer {
  padding: 11px 14px;
  border: 1px solid rgba(6, 182, 212, 0.22);
  border-left: 3px solid var(--sh-cyan);
  border-radius: var(--sh-radius-sm);
  background: rgba(6, 182, 212, 0.06);
  color: var(--sh-text-muted);
  font-size: 0.8rem;
  line-height: 1.5;
}
.sh-disclaimer :deep(.v-icon) { color: var(--sh-cyan); flex: none; }

.sh-ai-workspace {
  display: grid;
  grid-template-columns: 272px minmax(0, 1fr);
  gap: 16px;
  height: min(72vh, 720px);
  min-height: 540px;
}
.sh-conv-panel, .sh-chat-panel { overflow: hidden; min-width: 0; }

.sh-panel-head {
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  padding: 16px; border-bottom: 1px solid var(--sh-border);
}
.sh-panel-caption { font-size: 0.72rem; color: var(--sh-text-subtle); margin-top: 2px; }
.sh-conv-list { overflow-y: auto; flex: 1; padding: 10px; display: flex; flex-direction: column; gap: 2px; }

.sh-conv-item {
  display: flex; align-items: flex-start; gap: 10px; width: 100%;
  padding: 10px 12px; border: 1px solid transparent; border-radius: var(--sh-radius-sm);
  background: transparent; color: var(--sh-text); text-align: left; cursor: pointer;
  transition: background-color 140ms ease, border-color 140ms ease;
}
.sh-conv-item:hover { background: var(--sh-surface-hover); }
.sh-conv-item--active {
  background: var(--sh-primary-soft); border-color: rgba(13, 148, 136, 0.2);
}
.sh-conv-icon { color: var(--sh-text-subtle); margin-top: 2px; flex: none; }
.sh-conv-item--active .sh-conv-icon { color: var(--sh-primary); }
.sh-conv-copy { display: flex; flex-direction: column; gap: 2px; min-width: 0; }
.sh-conv-title {
  font-size: 0.82rem; font-weight: 600; line-height: 1.35;
  overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
}
.sh-conv-date { font-size: 0.7rem; color: var(--sh-text-subtle); }

.sh-chat-head {
  display: flex; align-items: center; justify-content: space-between; flex-wrap: wrap; gap: 8px;
  padding: 14px 20px; border-bottom: 1px solid var(--sh-border);
  background: var(--sh-surface-subtle);
}
.sh-ai-avatar {
  width: 36px; height: 36px; border-radius: 10px; flex: none;
  display: grid; place-items: center;
  background: var(--sh-primary-soft); color: var(--sh-primary);
}
.sh-chat-scroll { flex: 1; overflow-y: auto; padding: 22px 24px; min-height: 0; }

.sh-welcome { max-width: 620px; margin: 8% auto 0; text-align: center; }
.sh-welcome-icon {
  width: 64px; height: 64px; border-radius: 18px; margin: 0 auto 16px;
  display: grid; place-items: center;
  background: linear-gradient(135deg, var(--sh-primary-soft), rgba(6, 182, 212, 0.12));
  color: var(--sh-primary);
}
.sh-welcome-title { font-size: 1.15rem; font-weight: 700; letter-spacing: -0.02em; color: var(--sh-text); }
.sh-welcome-copy { font-size: 0.85rem; color: var(--sh-text-muted); margin-top: 6px; }
.sh-suggestion-label {
  font-size: 0.66rem; font-weight: 700; letter-spacing: 0.09em;
  color: var(--sh-text-subtle); margin: 26px 0 10px;
}
.sh-suggestion {
  display: inline-flex; align-items: center; gap: 7px;
  padding: 8px 12px; border-radius: var(--sh-radius-sm);
  border: 1px solid var(--sh-border); background: var(--sh-surface);
  color: var(--sh-text-muted); font-size: 0.78rem; font-weight: 500;
  cursor: pointer; text-align: left;
  transition: border-color 140ms ease, color 140ms ease, background-color 140ms ease;
}
.sh-suggestion :deep(.v-icon) { color: var(--sh-primary); flex: none; }
.sh-suggestion:hover {
  border-color: var(--sh-primary); color: var(--sh-text); background: var(--sh-primary-soft);
}

.sh-msg { display: flex; align-items: flex-start; gap: 10px; margin-bottom: 20px; }
.sh-msg--user { justify-content: flex-end; }
.sh-msg-avatar {
  width: 30px; height: 30px; border-radius: 8px; flex: none;
  display: grid; place-items: center;
  background: var(--sh-primary-soft); color: var(--sh-primary);
}
.sh-msg-body { display: flex; flex-direction: column; gap: 6px; max-width: 78%; min-width: 0; }
.sh-msg--user .sh-msg-body { align-items: flex-end; }
.sh-msg-meta {
  display: flex; align-items: center; gap: 8px;
  font-size: 0.68rem; font-weight: 700; letter-spacing: 0.04em;
  text-transform: uppercase; color: var(--sh-text-subtle);
}
.sh-msg-provider {
  font-weight: 600; text-transform: none; letter-spacing: 0;
  padding: 1px 6px; border-radius: 4px;
  background: var(--sh-surface-hover); color: var(--sh-text-muted);
}
.sh-bubble {
  padding: 12px 16px; border-radius: 12px;
  font-size: 0.875rem; line-height: 1.6; white-space: pre-line;
  word-break: break-word;
}
.sh-bubble--assistant {
  background: var(--sh-surface-subtle); border: 1px solid var(--sh-border);
  border-top-left-radius: 4px; color: var(--sh-text);
}
.sh-bubble--user {
  background: var(--sh-primary); color: #ffffff;
  border-top-right-radius: 4px;
}
.sh-citations { display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 2px; }
.sh-citations-label {
  font-size: 0.7rem; font-weight: 600; color: var(--sh-text-subtle); margin-right: 2px;
}
.sh-citation {
  display: inline-flex; align-items: center; gap: 5px;
  padding: 4px 8px; border-radius: 6px;
  border: 1px solid rgba(13, 148, 136, 0.25); background: var(--sh-primary-soft);
  color: var(--sh-primary-dark); font-size: 0.72rem; font-weight: 600;
  cursor: pointer; transition: border-color 140ms ease, background-color 140ms ease;
}
.sh-citation:hover { border-color: var(--sh-primary); }
[data-theme='dark'] .sh-citation { color: var(--sh-primary); }

.sh-typing {
  display: flex; align-items: center; gap: 10px;
  color: var(--sh-text-muted); font-size: 0.82rem;
}
.sh-typing-dots { display: inline-flex; gap: 4px; }
.sh-typing-dots span {
  width: 6px; height: 6px; border-radius: 50%; background: var(--sh-primary);
  animation: sh-typing-pulse 1.1s infinite ease-in-out;
}
.sh-typing-dots span:nth-child(2) { animation-delay: 0.15s; }
.sh-typing-dots span:nth-child(3) { animation-delay: 0.3s; }
@keyframes sh-typing-pulse {
  0%, 80%, 100% { opacity: 0.3; transform: translateY(0); }
  40% { opacity: 1; transform: translateY(-3px); }
}

.sh-composer {
  border-top: 1px solid var(--sh-border);
  padding: 14px 20px 18px;
  background: var(--sh-surface-subtle);
}
.sh-composer-eq { max-width: 320px; }
.sh-empty--compact { padding: 28px 12px; gap: 4px; }
.sh-empty-title { font-size: 0.82rem; font-weight: 600; color: var(--sh-text); }
.sh-empty-copy { font-size: 0.74rem; color: var(--sh-text-subtle); line-height: 1.45; }

@media (max-width: 959px) {
  .sh-ai-workspace { grid-template-columns: 1fr; height: auto; min-height: 0; }
  .sh-conv-panel { max-height: 220px; }
  .sh-chat-panel { height: 72vh; min-height: 480px; }
  .sh-msg-body { max-width: 90%; }
  .sh-chat-scroll { padding: 16px; }
  .sh-composer { padding: 12px 14px 16px; }
}
</style>
