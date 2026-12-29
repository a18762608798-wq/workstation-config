<template>
  <div
    v-if="$nav.currentLayout !== 'cover'"
    class="pointer-events-none fixed bottom-0 left-0 right-0 z-20"
  >
    <div
      class="flex items-center justify-between px-8 pb-2 text-[11px]"
      :class="$nav.currentLayout === 'section' ? 'text-slate-300/80' : 'text-slate-400'"
    >
      <span>{{ $slidev.configs.title || 'Presentation' }}</span>
      <span class="font-mono">{{ $nav.currentPage }} / {{ $nav.total }}</span>
    </div>
    <div class="h-[3px] w-full bg-slate-200/40">
      <div
        class="h-full bg-gradient-to-r from-blue-600 to-sky-400 transition-all duration-300"
        :style="{ width: `${($nav.currentPage / $nav.total) * 100}%` }"
      />
    </div>
  </div>
</template>
