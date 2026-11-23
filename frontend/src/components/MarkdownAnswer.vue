<script setup>
import { computed } from 'vue'
import { marked } from 'marked'
import DOMPurify from 'dompurify'

const props = defineProps({
  content: {
    type: String,
    default: '',
  },
})

// Markdownを変換し、表示可能なタグだけを残す
const safeHtml = computed(() => {
  const html = marked.parse(props.content, {
    async: false,
    gfm: true,
    breaks: true,
  })

  return DOMPurify.sanitize(html, {
    ALLOWED_TAGS: [
      'p', 'br', 'strong', 'em', 'del',
      'h1', 'h2', 'h3', 'h4', 'h5', 'h6',
      'ul', 'ol', 'li', 'blockquote',
      'pre', 'code', 'hr',
      'table', 'thead', 'tbody', 'tr', 'th', 'td',
    ],
    ALLOWED_ATTR: [],
  })
})
</script>

<template>
  <!-- 清浄化済みのHTMLだけを表示-->
  <!-- eslint-disable-next-line vue/no-v-html -->
  <div class="markdown-answer" v-html="safeHtml"></div>
</template>

<style scoped>
/* 回答の読みやすさと横幅を調整*/
.markdown-answer {
  line-height: 1.85;
  overflow-wrap: anywhere;
  margin-bottom: var(--space-lg);
}

.markdown-answer :deep(p) {
  margin: 0 0 1em;
}

.markdown-answer :deep(h1),
.markdown-answer :deep(h2),
.markdown-answer :deep(h3),
.markdown-answer :deep(h4),
.markdown-answer :deep(h5),
.markdown-answer :deep(h6) {
  font-size: 1.1rem;
  line-height: 1.5;
  margin: 1.4em 0 0.6em;
}

.markdown-answer :deep(ul),
.markdown-answer :deep(ol) {
  padding-left: 1.6em;
  margin: 0 0 1em;
}

.markdown-answer :deep(li) {
  margin-bottom: 0.45em;
}

.markdown-answer :deep(blockquote) {
  margin: 1em 0;
  padding: 0.5em 1em;
  border-left: 3px solid var(--color-rule);
  background: var(--color-paper-2);
}

.markdown-answer :deep(code) {
  padding: 0.15em 0.35em;
  background: var(--color-paper-2);
  font-size: 0.9em;
}

.markdown-answer :deep(pre) {
  overflow-x: auto;
  padding: 1em;
  background: var(--color-paper-2);
}

.markdown-answer :deep(pre code) {
  padding: 0;
}

.markdown-answer :deep(table) {
  display: block;
  max-width: 100%;
  overflow-x: auto;
  border-collapse: collapse;
  margin: 1em 0;
}

.markdown-answer :deep(th),
.markdown-answer :deep(td) {
  padding: 0.6em 0.8em;
  border: 1px solid var(--color-rule);
  text-align: left;
}

.markdown-answer :deep(th) {
  background: var(--color-paper-2);
}

.markdown-answer :deep(hr) {
  border: 0;
  border-top: 1px solid var(--color-rule);
  margin: 1.4em 0;
}
</style>