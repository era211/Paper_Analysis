import { defineStore } from 'pinia'
import { ref } from 'vue'
import { comparisonApi } from '@/api'

export const useComparisonStore = defineStore('comparison', () => {
  const comparisonResults = ref([])
  const currentComparison = ref(null)
  const selectedPapers = ref([])
  const loading = ref(false)
  const total = ref(0)

  const fetchComparisonResults = async (params = {}) => {
    loading.value = true
    try {
      const response = await comparisonApi.getAll(params)
      comparisonResults.value = response.data
      total.value = response.data.length
    } finally {
      loading.value = false
    }
  }

  const fetchComparisonById = async (id) => {
    loading.value = true
    try {
      const response = await comparisonApi.getById(id)
      currentComparison.value = response.data
      return response.data
    } finally {
      loading.value = false
    }
  }

  const comparePapers = async (paperIds, comparisonType = 'comprehensive') => {
    loading.value = true
    try {
      const response = await comparisonApi.compare(paperIds, comparisonType)
      currentComparison.value = response.data
      await fetchComparisonResults()
      return response.data
    } finally {
      loading.value = false
    }
  }

  const generateLiteratureReview = async (paperIds) => {
    loading.value = true
    try {
      const response = await comparisonApi.literatureReview(paperIds)
      currentComparison.value = response.data
      await fetchComparisonResults()
      return response.data
    } finally {
      loading.value = false
    }
  }

  const deleteComparison = async (id) => {
    loading.value = true
    try {
      await comparisonApi.delete(id)
      await fetchComparisonResults()
      if (currentComparison.value?.id === id) {
        currentComparison.value = null
      }
    } finally {
      loading.value = false
    }
  }

  const togglePaperSelection = (paper) => {
    const index = selectedPapers.value.findIndex(p => p.id === paper.id)
    if (index > -1) {
      selectedPapers.value.splice(index, 1)
    } else {
      selectedPapers.value.push(paper)
    }
  }

  const clearSelection = () => {
    selectedPapers.value = []
  }

  const isPaperSelected = (paperId) => {
    return selectedPapers.value.some(p => p.id === paperId)
  }

  return {
    comparisonResults,
    currentComparison,
    selectedPapers,
    loading,
    total,
    fetchComparisonResults,
    fetchComparisonById,
    comparePapers,
    generateLiteratureReview,
    deleteComparison,
    togglePaperSelection,
    clearSelection,
    isPaperSelected
  }
})
