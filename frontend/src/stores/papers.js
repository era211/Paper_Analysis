import { defineStore } from 'pinia'
import { ref } from 'vue'
import { paperApi } from '@/api'

export const usePapersStore = defineStore('papers', () => {
  const papers = ref([])
  const currentPaper = ref(null)
  const currentSummary = ref(null)
  const currentAnalysis = ref(null)
  const loading = ref(false)
  const total = ref(0)

  const fetchPapers = async (params = {}) => {
    loading.value = true
    try {
      const response = await paperApi.getAll(params)
      papers.value = response.data
      total.value = response.data.length
    } finally {
      loading.value = false
    }
  }

  const fetchPaperById = async (id) => {
    loading.value = true
    try {
      const response = await paperApi.getById(id)
      currentPaper.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  const uploadPaper = async (file) => {
    loading.value = true
    try {
      const response = await paperApi.upload(file)
      await fetchPapers()
      return response.data
    } finally {
      loading.value = false
    }
  }

  const deletePaper = async (id) => {
    loading.value = true
    try {
      await paperApi.delete(id)
      await fetchPapers()
      if (currentPaper.value?.id === id) {
        currentPaper.value = null
      }
    } finally {
      loading.value = false
    }
  }

  const searchPapers = async (keyword, params = {}) => {
    loading.value = true
    try {
      const response = await paperApi.search(keyword, params)
      papers.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  const generateSummary = async (id, summaryType = 'standard') => {
    loading.value = true
    try {
      const response = await paperApi.summarize(id, summaryType)
      currentSummary.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  const fetchSummary = async (id) => {
    try {
      const response = await paperApi.getSummary(id)
      currentSummary.value = response.data
      return response.data
    } catch {
      currentSummary.value = null
      return null
    }
  }

  const generateAnalysis = async (id, analysisType = 'deep') => {
    loading.value = true
    try {
      const response = await paperApi.analyze(id, analysisType)
      currentAnalysis.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  const fetchAnalysis = async (id) => {
    try {
      const response = await paperApi.getAnalysis(id)
      currentAnalysis.value = response.data
      return response.data
    } catch {
      currentAnalysis.value = null
      return null
    }
  }

  const askQuestion = async (id, question) => {
    loading.value = true
    try {
      const response = await paperApi.ask(id, question)
      return response.data
    } finally {
      loading.value = false
    }
  }

  return {
    papers,
    currentPaper,
    currentSummary,
    currentAnalysis,
    loading,
    total,
    fetchPapers,
    fetchPaperById,
    uploadPaper,
    deletePaper,
    searchPapers,
    generateSummary,
    fetchSummary,
    generateAnalysis,
    fetchAnalysis,
    askQuestion
  }
})
