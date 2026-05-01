<template>
  <div class="settings-container">
    <el-card>
      <template #header>
      <div class="card-header">
        <el-icon :size="24" color="#409EFF"><Setting /></el-icon>
        <h2>LLM 模型配置</h2>
        <el-button type="primary" @click="handleAddProvider">
          <el-icon><Plus /></el-icon>
          添加模型提供商
        </el-button>
      </div>
    </template>

      <el-alert
        type="info"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #title>
          配置说明
        </template>
        请配置至少一个大语言模型（LLM）提供商才能使用智能摘要、分析和对比功能。系统支持多个提供商，您可以设置其中一个为默认提供商。
      </el-alert>

      <el-table
        :data="providers"
        v-loading="loading"
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="display_name" label="提供商名称" min-width="150">
          <template #default="scope">
            <div class="provider-name">
              {{ scope.row.display_name }}
              <el-tag
                v-if="scope.row.is_default"
                type="success"
                effect="dark"
                size="small"
              >
                默认
              </el-tag>
              <el-tag
                v-else-if="!scope.row.is_active"
                type="info"
                size="small"
              >
                已禁用
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="标识符" width="120" />
        <el-table-column prop="base_url" label="API 地址" min-width="200" show-overflow-tooltip />
        <el-table-column prop="default_model" label="默认模型" width="180" show-overflow-tooltip />
        <el-table-column prop="api_key" label="API Key" width="200">
          <template #default="scope">
            <template v-if="scope.row.api_key">
              <span>{{ scope.row.api_key.slice(0, 8) }}...{{ scope.row.api_key.slice(-4) }}</span>
            </template>
            <template v-else>
              <el-tag type="danger" size="small">未配置</el-tag>
            </template>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="scope">
            <el-button
              type="primary"
              link
              @click="handleTestProvider(scope.row)"
            >
              测试连接
            </el-button>
            <el-button
              type="primary"
              link
              @click="handleEditProvider(scope.row)"
            >
              编辑
            </el-button>
            <el-button
              type="success"
              link
              v-if="!scope.row.is_default"
              @click="handleSetDefault(scope.row)"
            >
              设为默认
            </el-button>
            <el-button
              type="danger"
              link
              @click="handleDeleteProvider(scope.row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-empty v-if="providers.length === 0 && !loading" description="暂无配置的LLM提供商">
        <el-button type="primary" @click="handleAddProvider">添加第一个提供商</el-button>
      </el-empty>
    </el-card>

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑模型提供商' : '添加模型提供商'"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form
        ref="formRef"
        :model="formData"
        :rules="rules"
        label-width="100px"
      >
        <el-form-item label="提供商名称" prop="display_name">
          <el-input
            v-model="formData.display_name"
            placeholder="如：OpenAI、DeepSeek等"
          />
        </el-form-item>

        <el-form-item label="标识符" prop="name">
          <el-input
            v-model="formData.name"
            placeholder="英文标识符，如：openai、deepseek"
            :disabled="isEdit"
          />
          <div class="form-tip">创建后不可修改</div>
        </el-form-item>

        <el-form-item label="API 地址" prop="base_url">
          <el-select
            v-model="formData.base_url"
            placeholder="选择预设或手动输入"
            style="width: 100%"
            filterable
            allow-create
            :disabled="isEdit"
          >
            <el-option
              v-for="preset in presets"
              :key="preset.value"
              :label="preset.label"
              :value="preset.value"
            />
          </el-select>
          <div class="form-tip">
            预设地址：OpenAI (https://api.openai.com/v1), DeepSeek (https://api.deepseek.com/v1), 智谱AI, 通义千问, Ollama (本地)
          </div>
        </el-form-item>

        <el-form-item label="API Key" prop="api_key">
          <el-input
            v-model="formData.api_key"
            type="password"
            placeholder="请输入API密钥"
            show-password
          />
        </el-form-item>

        <el-form-item label="默认模型" prop="default_model">
          <el-input
            v-model="formData.default_model"
            placeholder="如：gpt-4-turbo-preview、deepseek-chat等"
          />
          <div class="form-tip">
            OpenAI: gpt-4-turbo-preview, gpt-3.5-turbo | DeepSeek: deepseek-chat, deepseek-coder
          </div>
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="2"
            placeholder="可选，描述此提供商的信息"
          />
        </el-form-item>

        <el-form-item label="状态">
          <el-switch
            v-model="formData.is_active"
            active-text="启用"
            inactive-text="禁用"
          />
        </el-form-item>

        <el-form-item label="设为默认">
          <el-switch
            v-model="formData.is_default"
            active-text="是"
            inactive-text="否"
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="handleTestConnection">测试连接</el-button>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ isEdit ? '保存修改' : '添加' }}
        </el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="testDialogVisible"
      title="测试连接结果"
      width="500px"
    >
      <div v-if="testResult">
        <el-alert
          :type="testResult.success ? 'success' : 'error'"
          show-icon
          style="margin-bottom: 15px"
        >
          <template #title>
            {{ testResult.success ? '连接成功' : '连接失败' }}
          </template>
          {{ testResult.success ? '模型响应正常' : testResult.error }}
        </el-alert>

        <div v-if="testResult.success && testResult.message">
          <el-divider content-position="left">模型响应</el-divider>
          <div class="response-content">{{ testResult.message }}</div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useSettingsStore } from '@/stores/settings'

const settingsStore = useSettingsStore()

const providers = ref([])
const loading = ref(false)
const dialogVisible = ref(false)
const testDialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const formRef = ref(null)
const testResult = ref(null)

const presets = [
  { label: 'OpenAI (https://api.openai.com/v1)', value: 'https://api.openai.com/v1' },
  { label: 'DeepSeek (https://api.deepseek.com/v1)', value: 'https://api.deepseek.com/v1' },
  { label: '智谱AI (https://open.bigmodel.cn/api/paas/v4)', value: 'https://open.bigmodel.cn/api/paas/v4' },
  { label: '通义千问 (https://dashscope.aliyuncs.com/compatible-mode/v1)', value: 'https://dashscope.aliyuncs.com/compatible-mode/v1' },
  { label: 'Ollama (本地 http://localhost:11434/v1)', value: 'http://localhost:11434/v1' }
]

const rules = {
  display_name: [{ required: true, message: '请输入提供商名称', trigger: 'blur' }],
  name: [
    { required: true, message: '请输入标识符', trigger: 'blur' },
    { pattern: /^[a-z0-9_]+$/, message: '标识符只能包含小写字母、数字和下划线', trigger: 'blur' }
  ],
  base_url: [{ required: true, message: '请输入API地址', trigger: 'blur' }]
}

const defaultFormData = {
  name: '',
  display_name: '',
  base_url: '',
  api_key: '',
  default_model: '',
  description: '',
  is_active: true,
  is_default: false
}

const formData = reactive({ ...defaultFormData })

const fetchProviders = async () => {
  loading.value = true
  try {
    providers.value = await settingsStore.fetchProviders(true)
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  Object.assign(formData, defaultFormData)
}

const handleAddProvider = () => {
  resetForm()
  isEdit.value = false
  dialogVisible.value = true
}

const handleEditProvider = (row) => {
  isEdit.value = true
  Object.assign(formData, {
    name: row.name,
    display_name: row.display_name,
    base_url: row.base_url,
    api_key: row.api_key || '',
    default_model: row.default_model || '',
    description: row.description || '',
    is_active: row.is_active,
    is_default: row.is_default
  })
  dialogVisible.value = true
}

const handleDeleteProvider = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除提供商 "${row.display_name}" 吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await settingsStore.deleteProvider(row.id)
    await fetchProviders()
  } catch (error) {
    if (error !== 'cancel') {
      console.error('Delete failed:', error)
    }
  }
}

const handleSetDefault = async (row) => {
  await settingsStore.setDefaultProvider(row.id)
  await fetchProviders()
}

const handleTestConnection = async () => {
  if (!formData.base_url || !formData.api_key) {
    ElMessage.warning('请先填写API地址和API Key')
    return
  }

  loading.value = true
  try {
    testResult.value = await settingsStore.testProvider(
      formData.base_url,
      formData.api_key,
      formData.default_model
    )
    testDialogVisible.value = true
  } finally {
    loading.value = false
  }
}

const handleTestProvider = async (row) => {
  if (!row.api_key) {
    ElMessage.warning('该提供商未配置API Key')
    return
  }

  loading.value = true
  try {
    testResult.value = await settingsStore.testExistingProvider(row.id)
    testDialogVisible.value = true
  } finally {
    loading.value = false
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        const submitData = { ...formData }

        if (isEdit.value) {
          const existing = providers.value.find(p => p.name === formData.name)
          if (existing) {
            await settingsStore.updateProvider(existing.id, submitData)
          }
        } else {
          await settingsStore.createProvider(submitData)
        }

        dialogVisible.value = false
        await fetchProviders()
      } finally {
        submitting.value = false
      }
    }
  })
}

onMounted(() => {
  fetchProviders()
})
</script>

<style scoped>
.settings-container {
  max-width: 1400px;
  margin: 0 auto;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
}

.card-header h2 {
  margin: 0;
  font-size: 20px;
  flex: 1;
}

.provider-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.response-content {
  padding: 12px;
  background-color: #f5f7fa;
  border-radius: 4px;
  white-space: pre-wrap;
  font-size: 14px;
  line-height: 1.6;
}
</style>
