<script setup lang="ts">
import type { HTMLAttributes } from 'vue'
import { cn } from '@/lib/utils'

interface Props {
  class?: HTMLAttributes['class']
}

const props = defineProps<Props>()
</script>

<template>
  <div
    :class="
      cn(
        'rounded-xl border border-border bg-card text-card-foreground shadow-card transition-shadow duration-200',
        'hover:shadow-card-hover',
        props.class,
      )
    "
  >
    <slot />
  </div>
</template>
