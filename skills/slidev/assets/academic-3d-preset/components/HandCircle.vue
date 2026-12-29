<script setup lang="ts">
withDefaults(
  defineProps<{
    at?: number | string
    color?: string
    strokeWidth?: number
  }>(),
  {
    at: 1,
    color: '#D55E00',
    strokeWidth: 2.2,
  },
)
</script>

<template>
  <span class="relative inline-block px-1 align-baseline">
    <slot />
    <svg
      v-click="at"
      viewBox="0 0 120 44"
      preserveAspectRatio="none"
      aria-hidden="true"
      class="hand-circle-svg pointer-events-none absolute -inset-x-1.5 -inset-y-1 w-[calc(100%+12px)] h-[calc(100%+8px)] overflow-visible"
    >
      <path
        pathLength="100"
        d="M 18,7 C 52,1 103,2 115,15 C 122,25 110,39 70,40 C 28,41 5,35 4,21 C 3,10 21,4 42,5"
        fill="none"
        :stroke="color"
        :stroke-width="strokeWidth"
        stroke-linecap="round"
        stroke-linejoin="round"
        vector-effect="non-scaling-stroke"
        class="hand-circle-path"
      />
    </svg>
  </span>
</template>

<style scoped>
.hand-circle-svg {
  transition: opacity 0.2s ease;
}

.hand-circle-path {
  stroke-dasharray: 102;
  stroke-dashoffset: 0;
  transition: stroke-dashoffset 0.45s cubic-bezier(0.22, 1, 0.36, 1);
}

.hand-circle-svg.slidev-vclick-hidden .hand-circle-path {
  stroke-dashoffset: 102;
  transition-duration: 0.15s;
}
</style>
