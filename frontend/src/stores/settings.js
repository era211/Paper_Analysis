import { defineStore } from 'pinia'
import { ref } from 'vue'
import { settingsApi } from '@/api'
import { ElMessage } from 'element-plus'

export const useSettingsStore = defineStore('settings', () => {
  const providers = ref([])
  const currentProvider = ref(null)
  const loading = ref(false)

  const fetchProviders = async (includeInactive = false) => {
    loading.value = true
    try {
      const response = await settingsApi.getProviders(includeInactive)
      providers.value = response.data
      return response.data
    } catch (error) {
      console.error('Failed to fetch providers:', error)
      return []
    } finally {
      loading.value = false
    }
  }

  const createProvider = async (providerData) => {
    loading.value = true
    try {
      const response = await settingsApi.createProvider(providerData)
      ElMessage.success('创建成功')
      await fetchProviders()
      return response.data
    } catch (error) {
      ElMessage.error('创建失败')
      return null
    } finally {
      loading.value = false
    }
  }

  const updateProvider = async (id, providerData) => {
    loading.value = true
    try {
      const response = await settingsApi.updateProvider(id, providerData)
      ElMessage.success('更新成功')
      await fetchProviders()
      return response.data
    } catch (error) {
      ElMessage.error('更新失败')
      return null
    } finally {
      loading.value = false
    }
  }

  const deleteProvider = async (id) => {
    loading.value = true
    try {
      await settingsApi.deleteProvider(id)
      ElMessage.success('删除成功')
      await fetchProviders()
      return true
    } catch (error) {
      ElMessage.error('删除失败')
      return false
    } finally {
      loading.value = false
    }
  }

  const setDefaultProvider = async (id) => {
    loading.value = true
    try {
      const response = await settingsApi.setDefaultProvider(id)
      ElMessage.success('设置默认成功')
      await fetchProviders()
      return response.data
    } catch (error) {
      ElMessage.error('设置失败')
      return null
    } finally {
      loading.value = false
    }
  }

  const testProvider = async (baseUrl, apiKey, model) => {
    loading.value = true
    try {
      const response = await settingsApi.testProvider(baseUrl, apiKey, model)
      return response.data
    } finally {
      loading.value = false
    }
  }

  const testExistingProvider = async (id, testMessage = "Hello!") => {
    loading.value = true
    try {
      const response = await settingsApi.testExistingProvider(id, testMessage)
      return response.data
    } finally {
      loading.value = false
    }
  }

  return {
    providers,
    currentProvider,
    loading,
    fetchProviders,
    createProvider,
    updateProvider,
    deleteProvider,
    setDefaultProvider,
    testProvider,
    testExistingProvider
  }
})
