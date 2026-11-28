import { ref, computed } from 'vue'

const pendingCount = ref(0)
const visible = ref(false)
const stuck = ref(false)

let showTimer: ReturnType<typeof setTimeout> | null = null
let stuckTimer: ReturnType<typeof setTimeout> | null = null

export const showOverlay = computed(() => visible.value)
export const isStuck = computed(() => stuck.value)

export function incrementLoading() {
  pendingCount.value++
  if (!showTimer) {
    showTimer = setTimeout(() => {
      if (pendingCount.value > 0) visible.value = true
      showTimer = null
    }, 200)
  }
  if (!stuckTimer) {
    stuckTimer = setTimeout(() => {
      if (pendingCount.value > 0) stuck.value = true
      stuckTimer = null
    }, 8000)
  }
}

export function decrementLoading() {
  pendingCount.value = Math.max(0, pendingCount.value - 1)
  if (pendingCount.value === 0) {
    visible.value = false
    stuck.value = false
    if (showTimer) { clearTimeout(showTimer); showTimer = null }
    if (stuckTimer) { clearTimeout(stuckTimer); stuckTimer = null }
  }
}
