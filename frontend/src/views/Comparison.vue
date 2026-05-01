<template>
  <div class="comparison-container">
    <el-tabs v-model="activeTab">
      <el-tab-pane label="新建对比" name="create">
        <el-card>
          <template #header>
          <div class="card-header">
            <el-icon :size="24" color="#409EFF"><Share /></el-icon>
            <h2>选择论文进行对比分析</h2>
          </div>
        </template>

          <el-alert
            type="info"
            show-icon
            style="margin-bottom: 20px"
          >
            <template #title>
              提示
            </template>
            请选择至少2篇论文进行对比分析。您可以从下方列表中选择论文，或者使用搜索功能快速定位。
          </el-alert>

          <div class="selection-bar" v-if="selectedPapers.length > 0">
            <div class="selected-info">
              <el-tag type="success">已选择 {{ selectedPapers.length }} 篇论文</el-tag>
              <div class="selected-papers">
                <el-tag
                  v-for="paper in selectedPapers"
                  :key="paper.id"
                  closable
                  @close="toggleSelection(paper)"
                  style="margin-right: 5px"
                >
                  {{ paper.title }}
                </el-tag>
              </div>
            </div>
            <div class="actions">
              <el-select v-model="comparisonType" style="width: 180px">
                <el-option label="综合对比" value="comprehensive" />
                <el-option label="方法对比" value="methodology" />
                <el-option label="结果对比" value="results" />
              </el-select>
              <el-button
                type="primary"
                @click="startComparison"
                :loading="comparing"
                :disabled="selectedPapers.length < 2"
              >
                开始对比分析
              </el-button>
              <el-button
                type="success"
                @click="generateReview"
                :loading="generatingReview"
                :disabled="selectedPapers.length < 2"
              >
                生成文献综述
              </el-button>
              <el-button @click="clearSelection">
                清除选择
              </el-button>
            </div>
          </div>

          <el-divider />

          <div class="search-bar">
            <el-input
              v-model="searchKeyword"
              placeholder="搜索论文..."
              style="width: 300px"
              @keyup.enter="searchPapers"
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
            <el-button @click="searchPapers">搜索</el-button>
            <el-button @click="resetSearch">重置</el-button>
          </div>

          <el-table
            :data="papers"
            v-loading="loading"
            style="margin-top: 20px"
            @selection-change="handleSelectionChange"
          >
            <el-table-column type="selection" width="55" />
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="title" label="标题" min-width="300">
              <template #default="scope">
                <div class="paper-title">
                  {{ scope.row.title }}
                  <el-tag v-if="isPaperSelected(scope.row.id)" type="success" size="small">
                    已选择
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            <el-table-column prop="authors" label="作者" width="200" show-overflow-tooltip />
            <el-table-column prop="publication_year" label="年份" width="100" />
            <el-table-column label="操作" width="100">
              <template #default="scope">
                <el-button
                  type="primary"
                  link
                  @click="toggleSelection(scope.row)"
                >
                  {{ isPaperSelected(scope.row.id) ? '取消选择' : '选择' }}
                </el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <el-tab-pane label="历史记录" name="history">
        <el-card>
          <template #header>
          <div class="card-header">
            <el-icon :size="24" color="#409EFF"><Clock /></el-icon>
            <h2>对比分析历史</h2>
          </div>
        </template>

          <el-table
            :data="comparisonResults"
            v-loading="loadingHistory"
            style="width: 100%"
          >
            <el-table-column prop="id" label="ID" width="80" />
            <el-table-column prop="name" label="名称" min-width="250">
              <template #default="scope">
                <el-link type="primary" @click="viewDetail(scope.row)">
                  {{ scope.row.name }}
                </el-link>
              </template>
            </el-table-column>
            <el-table-column prop="comparison_type" label="类型" width="120">
              <template #default="scope">
                <el-tag :type="getComparisonTypeTag(scope.row.comparison_type)">
                  {{ getComparisonTypeName(scope.row.comparison_type) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="papers_count" label="论文数量" width="100">
              <template #default="scope">
                <el-tag>{{ scope.row.papers_count }} 篇</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="创建时间" width="180">
              <template #default="scope">
                {{ formatDate(scope.row.created_at) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="150">
              <template #default="scope">
                <el-button type="primary" link @click="viewDetail(scope.row)">
                  查看详情
                </el-button>
                <el-button type="danger" link @click="deleteComparison(scope.row)">
                  删除
                </el-button>
              </template>
            </el-table-column>
          </el-table>

          <el-empty v-if="comparisonResults.length === 0 && !loadingHistory" description="暂无对比记录" />
        </el-card>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { usePapersStore } from '@/stores/papers'
import { useComparisonStore } from '@/stores/comparison'
import { paperApi, comparisonApi } from '@/api'

const router = useRouter()
const papersStore = usePapersStore()
const comparisonStore = useComparisonStore()

const activeTab = ref('create')
const papers = ref([])
const loading = ref(false)
const loadingHistory = ref(false)
const searchKeyword = ref('')
const comparisonType = ref('comprehensive')
const comparing = ref(false)
const generatingReview = ref(false)
const comparisonResults = ref([])

const selectedPapers = computed(() => comparisonStore.selectedPapers)

const fetchPapers = async () => {
  loading.value = true
  try {
    const response = await paperApi.getAll()
    papers.value = response.data
  } finally {
    loading.value = false
  }
}

const searchPapers = async () => {
  if (!searchKeyword.value.trim()) {
    await fetchPapers()
    return
  }

  loading.value = true
  try {
    const response = await paperApi.search(searchKeyword.value.trim())
    papers.value = response.data
  } finally {
    loading.value = false
  }
}

const resetSearch = () => {
  searchKeyword.value = ''
  fetchPapers()
}

const handleSelectionChange = (selection) => {
  comparisonStore.selectedPapers = selection
}

const toggleSelection = (paper) => {
  comparisonStore.togglePaperSelection(paper)
}

const clearSelection = () => {
  comparisonStore.clearSelection()
}

const isPaperSelected = (paperId) => {
  return comparisonStore.isPaperSelected(paperId)
}

const startComparison = async () => {
  if (selectedPapers.value.length < 2) {
    ElMessage.warning('请至少选择2篇论文')
    return
  }

  comparing.value = true
  try {
    const paperIds = selectedPapers.value.map(p => p.id)
    const result = await comparisonStore.comparePapers(paperIds, comparisonType.value)
    ElMessage.success('对比分析完成')
    router.push(`/comparison/${result.id}`)
  } finally {
    comparing.value = false
  }
}

const generateReview = async () => {
  if (selectedPapers.value.length < 2) {
    ElMessage.warning('请至少选择2篇论文')
    return
  }

  generatingReview.value = true
  try {
    const paperIds = selectedPapers.value.map(p => p.id)
    const result = await comparisonStore.generateLiteratureReview(paperIds)
    ElMessage.success('文献综述生成完成')
    router.push(`/comparison/${result.id}`)
  } finally {
    generatingReview.value = false
  }
}

const fetchComparisonHistory = async () => {
  loadingHistory.value = true
  try {
    const response = await comparisonApi.getAll()
    comparisonResults.value = response.data
  } finally {
    loadingHistory.value = false
  }
}

const viewDetail = (row) => {
  router.push(`/comparison/${row.id}`)
}

const deleteComparison = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这条对比记录吗？',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await comparisonStore.deleteComparison(row.id)
    ElMessage.success('删除成功')
    await fetchComparisonHistory()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const getComparisonTypeName = (type) => {
  const typeMap = {
    'comprehensive': '综合对比',
    'methodology': '方法对比',
    'results': '结果对比',
    'literature_review': '文献综述'
  }
  return typeMap[type] || type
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

onMounted(() => {
  fetchPapers()
  fetchComparisonHistory()
})
</script>

<style scoped>
.comparison-container {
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
}

.selection-bar {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 15px;
  background-color: #f5f7fa;
  border-radius: 8px;
}

.selected-info {
  display: flex;
  flex-direction: column;
  gap: 10px;
  flex: 1;
}

.selected-papers {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
  margin-top: 5px;
}

.actions {
  display: flex;
  gap: 10px;
  margin-left: 20px;
}

.search-bar {
  display: flex;
  gap: 10px;
}

.paper-title {
  display: flex;
  align-items: center;
  gap: 8px;
}
</style>
