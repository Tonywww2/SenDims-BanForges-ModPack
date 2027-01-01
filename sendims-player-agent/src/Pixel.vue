<script setup lang="ts">
import {computed} from 'vue'
const props=defineProps<{item:string}>()
const byId:Record<string,string>={
 'slashblade:proudsoul_tiny':'B','kubejs:garden_lighter':'A','tofucraft:tofu_core':'C',
 'slashblade_sendims:deeprealm_certificate':'D','dustandash:bloody_flint':'E',
 'dustandash:sharpen_flint':'F','minecraft:flowering_azalea':'G','minecraft:flint':'H'
}
const sprites:Record<string,string[]>={
  B:['破碎的耀魂','m5 1h4v2h2v2h2v6h-2v2H7v2H3v-2H1V8h2V5h2z','M6 3h3v2h2v5H9v2H5v1H3V9h2V6h1z','M6 3h2v3H6v3H4v2H3V8h1V6h1V4h1zM9 8h2v2H9z','#245383','#55baf3','#ddfbff'],
  A:['花园火石','M5 1h5v2h2v3h2v6h-2v2H8v-2h2V9H7v2H5v3H1V9h2V7h3V5H4V3h1z','M6 2h3v2h2v2H8V5H6zM4 8h4v2H5v2H2v-2h2zM11 7h2v5h-2z','M9 3h2v1H9zM5 4h3v2H5zM6 7h2v1H6zM11 8h1v2h-1z','#224c45','#54aa82','#ffce72'],
  C:['豆腐能剑核心','M5 1h6v2h2v2h2v6h-2v2h-2v2H5v-2H3v-2H1V5h2V3h2z','M5 3h6v2h2v6h-2v2H5v-2H3V5h2z','M6 3h4v2H6zM3 5h3v5H3zM7 7h3v3H7zM9 11h2v2H9z','#885027','#e9a444','#fff0b2'],
  D:['深境证章','M3 1h10v2h2v8h-2v2h-3v2H6v-2H3v-2H1V3h2z','M3 3h10v7h-2v2H9v1H7v-1H5v-2H3z','M7 3h2v2h2v2h2v1h-2v2H9v2H7v-2H5V8H3V7h2V5h2z','#603323','#be6d32','#ffda7b','M7 5h2v2h1v2H9v1H7V9H6V7h1z','#158476'],
  E:['染血的燧石片','M9 1h5v5h-2v3h-2v2H7v2H4v2H1V9h2V7h2V5h2V3h2z','M9 3h3v2h-2v3H8v2H5v2H3V9h2V7h2V5h2z','M3 8h2V6h2v4H5v2H3zM8 5h2v2H8z','#482933','#b03e46','#ff8e67'],
  F:['锋利的燧石片','M9 1h5v5h-2v3h-2v2H7v2H4v2H1V9h2V7h2V5h2V3h2z','M9 3h3v2h-2v3H8v2H5v2H3V9h2V7h2V5h2z','M9 2h3v2H9v2H7v2H5V6h2V4h2z','#33414e','#69839b','#d4e2ee'],
  G:['盛开的杜鹃花丛','M5 1h5v2h4v3h2v5h-4v2H9v2H7v-2H4v-2H1V5h2V3h2z','M5 3h5v1h3v3h1v3H9v2H6v-2H3V5h2z','M4 4h3v2H4zM9 7h3v3H9zM5 9h2v2H5z','#2d5436','#72ac59','#ffa2c1'],
  H:['燧石','M6 2h5v2h2v3h2v4h-2v2H8v2H3v-2H1V8h2V5h3z','M6 4h4v2h2v4H9v2H4V8h2z','M6 4h3v2H6zM4 7h2v3H4z','#252e39','#526176','#abbacf'],
 other:['物品','M7 1h2v2h2v2h2v2h2v2h-2v2h-2v2H9v2H7v-2H5v-2H3V9H1V7h2V5h2V3h2Z','M7 3h2v2h2v2h2v2h-2v2H9v2H7v-2H5V9H3V7h2V5h2Z','M7 4h2v2H7v2H5V6h2z','#526276','#9badbe','#ecf6fa']
}
const sprite=computed(()=>sprites[byId[props.item]||props.item]??sprites.other)
</script>

<template>
  <svg class="pixel" viewBox="0 0 16 16" shape-rendering="crispEdges" aria-hidden="true">
    <path v-for="i in [1,2,3]" :key="i" :d="sprite[i]" :fill="sprite[i+3]" />
    <path v-if="sprite[7]" :d="sprite[7]" :fill="sprite[8]" />
  </svg>
</template>
