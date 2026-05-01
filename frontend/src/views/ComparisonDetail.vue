<template>
  <div class="comparison-detail-container">
    <el-card v-loading="loading">
      <template #header>
      <div class="card-header">
        <el-button link @click="goBack">
          <el-icon><ArrowLeft /></el-icon>
          返回
        </el-button>
        <h2>{{ comparison?.name || '加载中...' }}</h2>
        <el-tag :type="getComparisonTypeTag(comparison?.comparison_type)" size="large">
          {{ getComparisonTypeName(comparison?.comparison_type) }}
        </el-tag>
      </div>
    </template>

      <el-descriptions :column="3" border v-if="comparison">
        <el-descriptions-item label="对比类型">
          <el-tag :type="getComparisonTypeTag(comparison.comparison_type)">
            {{ getComparisonTypeName(comparison.comparison_type) }}
          </el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="论文数量">
          <el-tag>{{ comparison.papers_count }} 篇</el-tag>
        </el-descriptions-item>
        <el-descriptions-item label="创建时间">
          {{ formatDate(comparison.created_at) }}
        </el-descriptions-item>
      </el-descriptions>
    </el-card>

    <el-tabs v-model="activeTab" style="margin-top: 20px">
      <el-tab-pane label="总体分析" name="overview">
        <el-card>
          <template #header>
          <div class="section-header">
            <el-icon><Document /></el-icon>
            总体概述
          </div>
        </template>

          <el-alert type="info" style="margin-bottom: 20px" v-if="comparison?.overview">
            <template #title>
              总体分析
            </template>
            <p>{{ comparison.overview }}</p>
          </el-alert>

          <el-row :gutter="20" v-if="comparison?.similarities?.length > 0 || comparison?.differences?.length > 0">
            <el-col :span="12" v-if="comparison?.similarities?.length > 0">
              <el-card shadow="hover">
                <template #header>
                  <div class="section-title">
                    <el-icon><Check /></el-icon>
                    相似之处
                  </div>
                </template>
                <ul class="points-list">
                  <li v-for="(item, index) in comparison.similarities" :key="index">
                    <el-tag type="success">{{ index + 1 }}</el-tag>
                    {{ item }}
                  </li>
                </ul>
              </el-card>
            </el-col>
            <el-col :span="12" v-if="comparison?.differences?.length > 0">
              <el-card shadow="hover">
                <template #header>
                  <div class="section-title">
                    <el-icon><Close /></el-icon>
                    不同之处
                  </div>
                </template>
                <ul class="points-list">
                  <li v-for="(item, index) in comparison.differences" :key="index">
                    <el-tag type="warning">{{ index + 1 }}</el-tag>
                    {{ item }}
                  </li>
                </ul>
              </el-card>
            </el-col>
          </el-row>
        </el-card>

        <el-card style="margin-top: 20px" v-if="comparison?.methodologies_comparison">
          <template #header>
          <div class="section-header">
            <el-icon><Tools /></el-icon>
            研究方法对比
          </div>
        </template>
          <div class="content-text">
            {{ comparison.methodologies_comparison }}
          </div>
        </el-card>

        <el-card style="margin-top: 20px" v-if="comparison?.results_comparison">
          <template #header>
          <div class="section-header">
            <el-icon><DataAnalysis /></el-icon>
            实验结果对比
          </div>
        </template>
          <div class="content-text">
            {{ comparison.results_comparison }}
          </div>
        </el-card>

        <el-card style="margin-top: 20px" v-if="comparison?.contributions_comparison">
          <template #header>
          <div class="section-header">
            <el-icon><Star /></el-icon>
            学术贡献对比
          </div>
        </template>
          <div class="content-text">
            {{ comparison.contributions_comparison }}
          </div>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="研究空白与方向" name="gaps">
        <el-card v-if="comparison?.research_gaps?.length > 0">
          <template #header>
          <div class="section-header">
            <el-icon><Search /></el-icon>
            研究空白
          </div>
        </template>
          <el-timeline>
            <el-timeline-item
              v-for="(gap, index) in comparison.research_gaps"
              :key="index"
              placement="top"
              :type="index % 2 === 0 ? 'primary' : 'warning'"
            >
              <el-card shadow="hover">
                <h4>研究空白 {{ index + 1 }}</h4>
                <p>{{ gap }}</p>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>

        <el-card style="margin-top: 20px" v-if="comparison?.future_research_directions">
          <template #header>
          <div class="section-header">
            <el-icon><TrendCharts /></el-icon>
            未来研究方向
          </div>
        </template>
          <div class="content-text">
            {{ comparison.future_research_directions }}
          </div>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="论文详情对比" name="papers">
        <el-card>
          <template #header>
          <div class="section-header">
            <el-icon><FolderOpened /></el-icon>
            参与对比的论文
          </div>
        </template>

          <el-table
            :data="comparison?.items || []"
            style="width: 100%"
          >
            <el-table-column prop="paper_title" label="论文标题" min-width="250">
              <template #default="scope">
                <el-link type="primary" @click="goToPaper(scope.row.paper_id)">
                  {{ scope.row.paper_title }}
                </el-link>
              </template>
            </el-table-column>
            <el-table-column prop="paper_authors" label="作者" width="200" show-overflow-tooltip />
            <el-table-column prop="paper_year" label="年份" width="100" />
            <el-table-column prop="objectives" label="研究目标" min-width="200" show-overflow-tooltip />
            <el-table-column prop="methodology" label="研究方法" min-width="200" show-overflow-tooltip />
          </el-table>
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { comparisonApi } from '@/api'

const route = useRoute()
const router = useRouter()

const resultId = computed(() => route.params.id)
const comparison = ref(null)
const loading = ref(false)
const activeTab = ref('overview')

const goBack = () => {
  router.push('/comparison')
}

const goToPaper = (paperId) => {
  if (paperId) {
    router.push(`/papers/${paperId}`)
  }
}

const fetchComparison = async () => {
  loading.value = true
  try {
    const response = await comparisonApi.getById(resultId.value)
    comparison.value = response.data
  } finally {
    loading.value = false
  }
}

const getComparisonTypeName = (type) => {
  const typeMap = {
    'comprehensive': '综合对比',
    'methodology': '方法对比',
    'results': '结果对比',
    'literature_review': '文献综述'
  }
  return typeMap[type] || type || '未知'
}

const getComparisonTypeTag = (type) => {
  const typeMap = {
    'comprehensive': 'primary',
    'methodology': 'warning',
    'results': 'success',
    'literature_review': 'info'
  }
  return typeMap[type] || ''
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

watch(resultId, () => {
  fetchComparison()
})

onMounted(() => {
  fetchComparison()
})
</script>

<style scoped>
.comparison-detail-container {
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

.section-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
  font-size: 16px;
}

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.points-list {
  list-style: none;
  padding: 0;
  margin: 0;
}

.points-list li {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  padding: 10px 0;
  border-bottom: 1px solid #ebeef5;
}

.points-list li:last-child {
  border-bottom: none;
}

.content-text {
  line-height: 1.8;
  color: #303133;
  white-space: pre-wrap;
}
</style>
