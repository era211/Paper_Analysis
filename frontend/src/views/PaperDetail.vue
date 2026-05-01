<template>
  <div class="paper-detail-container">
    <el-card v-loading="loading" class="paper-card">
      <template #header>
      <div class="card-header">
        <el-button link @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回列表
        </el-button>
        <h2>{{ paper?.title || '加载中...' }}</h2>
        <div class="header-actions">
          <el-button type="primary" @click="downloadPaper">
            <el-icon><Download /></el-icon>
            下载论文
          </el-button>
        </div>
      </div>
    </template>

      <el-descriptions :column="2" border v-if="paper">
        <el-descriptions-item label="作者">
          {{ paper.authors || '未知' }}
        </el-descriptions-item>
        <el-descriptions-item label="发表年份">
          {{ paper.publication_year || '未知' }}
        </el-descriptions-item>
        <el-descriptions-item label="关键词" :span="2">
          {{ paper.keywords || '未知' }}
        </el-descriptions-item>
        <el-descriptions-item label="上传时间" :span="2">
          {{ formatDate(paper.created_at) }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-tabs v-model="activeTab" class="detail-tabs" style="margin-top: 20px">
      <el-tab-pane label="摘要" name="summary">
        <el-card>
          <template #header>
          <div class="tab-header">
            <span>论文摘要</span>
            <div class="tab-actions">
              <el-select v-model="summaryType" style="width: 150px" @change="generateSummary">
                <el-option label="标准摘要" value="standard" />
                <el-option label="详细摘要" value="detailed" />
                <el-option label="结构化摘要" value="structured" />
              </el-select>
              <el-button type="primary" @click="generateSummary" :loading="generating">
                生成摘要
              </el-button>
            </div>
          </div>
        </template>

          <div v-if="summary" class="summary-content">
            <el-alert v-if="summary.content" type="info" style="margin-bottom: 20px">
              <template #title>
                摘要内容
              </template>
              <p>{{ summary.content }}</p>
            </el-alert>

            <el-row :gutter="20" v-if="summary.research_objectives || summary.methodology || summary.results || summary.conclusions">
              <el-col :span="12">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><Target /></el-icon>
                      研究目标
                    </div>
                  </template>
                  <p>{{ summary.research_objectives || '暂无' }}</p>
                </el-card>
              </el-col>
              <el-col :span="12">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><Tools /></el-icon>
                      研究方法
                    </div>
                  </template>
                  <p>{{ summary.methodology || '暂无' }}</p>
                </el-card>
              </el-col>
              <el-col :span="12" style="margin-top: 20px">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><DataAnalysis /></el-icon>
                      实验结果
                    </div>
                  </template>
                  <p>{{ summary.results || '暂无' }}</p>
                </el-card>
              </el-col>
              <el-col :span="12" style="margin-top: 20px">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><Check /></el-icon>
                      研究结论
                    </div>
                  </template>
                  <p>{{ summary.conclusions || '暂无' }}</p>
                </el-card>
              </el-col>
            </el-row>

            <el-card shadow="hover" style="margin-top: 20px" v-if="summary.key_points?.length > 0">
              <template #header>
                <div class="section-title">
                  <el-icon><List /></el-icon>
                  核心要点
                </div>
              </template>
              <ul class="key-points-list">
                <li v-for="(point, index) in summary.key_points" :key="index">
                  <el-tag type="primary">{{ index + 1 }}</el-tag>
                  {{ point }}
                </li>
              </ul>
            </el-card>
          </div>

          <el-empty v-else description="暂无摘要，请点击生成摘要按钮">
            <el-button type="primary" @click="generateSummary">生成摘要</el-button>
          </el-empty>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="深度分析" name="analysis">
        <el-card>
          <template #header>
          <div class="tab-header">
            <span>论文深度分析</span>
            <div class="tab-actions">
              <el-select v-model="analysisType" style="width: 150px" @change="generateAnalysis">
                <el-option label="全面分析" value="deep" />
                <el-option label="方法分析" value="methodology" />
                <el-option label="贡献分析" value="contribution" />
              </el-select>
              <el-button type="primary" @click="generateAnalysis" :loading="analyzing">
                生成分析
              </el-button>
            </div>
          </div>
        </template>

          <div v-if="analysis" class="analysis-content">
            <el-alert type="info" style="margin-bottom: 20px">
              <template #title>
                分析概述
              </template>
              <p>{{ analysis.content }}</p>
            </el-alert>

            <el-row :gutter="20">
              <el-col :span="12" v-if="analysis.methodology_analysis">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><Tools /></el-icon>
                      方法分析
                    </div>
                  </template>
                  <p>{{ analysis.methodology_analysis }}</p>
                </el-card>
              </el-col>
              <el-col :span="12" v-if="analysis.contribution_analysis">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><Star /></el-icon>
                      贡献分析
                    </div>
                  </template>
                  <p>{{ analysis.contribution_analysis }}</p>
                </el-card>
              </el-col>
              <el-col :span="12" style="margin-top: 20px" v-if="analysis.limitations_analysis">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><Warning /></el-icon>
                      局限性分析
                    </div>
                  </template>
                  <p>{{ analysis.limitations_analysis }}</p>
                </el-card>
              </el-col>
              <el-col :span="12" style="margin-top: 20px" v-if="analysis.future_directions">
                <el-card shadow="hover">
                  <template #header>
                    <div class="section-title">
                      <el-icon><TrendCharts /></el-icon>
                      未来方向
                    </div>
                  </template>
                  <p>{{ analysis.future_directions }}</p>
                </el-card>
              </el-col>
            </el-row>

            <el-card shadow="hover" style="margin-top: 20px" v-if="analysis.technical_terms?.length > 0">
              <template #header>
                <div class="section-title">
                  <el-icon><Document /></el-icon>
                  关键术语
                </div>
              </template>
              <el-table :data="analysis.technical_terms">
                <el-table-column prop="term" label="术语" width="200" />
                <el-table-column prop="explanation" label="解释" />
              </el-table>
            </el-card>
          </div>

          <el-empty v-else description="暂无分析结果，请点击生成分析按钮">
            <el-button type="primary" @click="generateAnalysis">生成分析</el-button>
          </el-empty>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="智能问答" name="qa">
        <el-card>
          <template #header>
          <div class="tab-header">
            <span>智能问答</span>
            <span class="sub-title">基于论文内容进行智能问答</span>
          </div>
        </template>

          <div class="qa-container">
            <el-input
              v-model="question"
              type="textarea"
              :rows="2"
              placeholder="请输入您的问题..."
              @keyup.enter="askQuestion"
            />
            <el-button
              type="primary"
              style="margin-top: 10px"
              @click="askQuestion"
              :loading="asking"
            >
              提问
            </el-button>

            <div class="qa-history" v-if="qaHistory.length > 0">
              <div v-for="(item, index) in qaHistory" :key="index" class="qa-item">
                <div class="qa-question">
                  <el-tag type="primary">问题</el-tag>
                  <span>{{ item.question }}</span>
                </div>
                <div class="qa-answer">
                  <el-tag type="success">回答</el-tag>
                  <span>{{ item.answer }}</span>
                </div>
              </div>
            </div>
          </div>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { usePapersStore } from '@/stores/papers'
import { paperApi } from '@/api'

const route = useRoute()
const router = useRouter()
const papersStore = usePapersStore()

const paperId = computed(() => route.params.id)
const paper = ref(null)
const loading = ref(false)
const activeTab = ref('summary')
const summaryType = ref('standard')
const analysisType = ref('deep')
const summary = ref(null)
const analysis = ref(null)
const generating = ref(false)
const analyzing = ref(false)
const asking = ref(false)
const question = ref('')
const qaHistory = ref([])

const goBack = () => {
  router.push('/papers')
}

const fetchPaper = async () => {
  loading.value = true
  try {
    paper.value = await papersStore.fetchPaperById(paperId.value)
    await fetchSummary()
    await fetchAnalysis()
  } finally {
    loading.value = false
  }
}

const fetchSummary = async () => {
  const result = await papersStore.fetchSummary(paperId.value)
  summary.value = result
}

const fetchAnalysis = async () => {
  const result = await papersStore.fetchAnalysis(paperId.value)
  analysis.value = result
}

const generateSummary = async () => {
  generating.value = true
  try {
    summary.value = await papersStore.generateSummary(paperId.value, summaryType.value)
    ElMessage.success('摘要生成成功')
  } finally {
    generating.value = false
  }
}

const generateAnalysis = async () => {
  analyzing.value = true
  try {
    analysis.value = await papersStore.generateAnalysis(paperId.value, analysisType.value)
    ElMessage.success('分析生成成功')
  } finally {
    analyzing.value = false
  }
}

const askQuestion = async () => {
  if (!question.value.trim()) {
    ElMessage.warning('请输入问题')
    return
  }

  asking.value = true
  try {
    const result = await papersStore.askQuestion(paperId.value, question.value)
    qaHistory.value.unshift({
      question: question.value,
      answer: result.answer
    })
    question.value = ''
  } finally {
    asking.value = false
  }
}

const downloadPaper = async () => {
  if (!paper.value) return
  try {
    const response = await paperApi.download(paper.value.id)
    const blob = new Blob([response.data], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = paper.value.file_name || 'paper.pdf'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch {
    ElMessage.error('下载失败')
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

watch(paperId, () => {
  fetchPaper()
})

onMounted(() => {
  fetchPaper()
})
</script>

<style scoped>
.paper-detail-container {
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
  font-size: 18px;
  flex: 1;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.tab-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.tab-actions {
  display: flex;
  gap: 10px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.key-points-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.key-points-list li {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
}

.key-points-list li:last-child {
  border-bottom: none;
}

.qa-container {
  max-width: 800px;
}

.qa-history {
  margin-top: 20px;
}

.qa-item {
  margin-bottom: 20px;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.qa-question {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 10px;
}

.qa-answer {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}

.sub-title {
  font-size: 14px;
  color: #909399;
  margin-left: 10px;
}
</style>
