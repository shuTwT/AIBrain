<script setup lang="ts">
import { computed } from 'vue'

interface Props {
  variant?: 'default' | 'destructive' | 'outline' | 'secondary' | 'ghost' | 'link'
  size?: 'default' | 'sm' | 'lg' | 'icon'
  disabled?: boolean
  loading?: boolean
}

const props = withDefaults(defineProps<Props>(), {
  variant: 'default',
  size: 'default',
  disabled: false,
  loading: false,
})

const buttonClasses = computed(() => {
  const base = 'inline-flex items-center justify-center rounded-md font-medium transition-colors focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2 disabled:pointer-events-none disabled:opacity-50 cursor-pointer'

  const variants = {
    default: 'bg-[#22C55E] text-white hover:bg-[#16A34A]',
    destructive: 'bg-red-600 text-white hover:bg-red-700',
    outline: 'border border-[rgba(255,255,255,0.1)] bg-transparent hover:bg-[rgba(255,255,255,0.05)] hover:text-[#F8FAFC]',
    secondary: 'bg-[#334155] text-[#F8FAFC] hover:bg-[#475569]',
    ghost: 'hover:bg-[rgba(255,255,255,0.05)] hover:text-[#F8FAFC]',
    link: 'text-[#22C55E] underline-offset-4 hover:underline',
  }

  const sizes = {
    default: 'h-10 px-4 py-2 text-sm',
    sm: 'h-9 px-3 text-xs',
    lg: 'h-11 px-8 text-base',
    icon: 'h-10 w-10',
  }

  return `${base} ${variants[props.variant]} ${sizes[props.size]}`
})
</script>

<template>
  <button :class="buttonClasses" :disabled="disabled || loading">
    <span v-if="loading" class="loading-spinner" />
    <slot />
  </button>
</template>

<style scoped>
.loading-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid transparent;
  border-top-color: currentColor;
  border-radius: 50%;
  animation: spin 0.6s linear infinite;
  margin-right: 8px;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}
</style>