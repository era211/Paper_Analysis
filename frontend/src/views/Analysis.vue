<template>
  <div class="analysis-container">
    <el-card>
      <template #header>
      <div class="card-header">
        <el-icon :size="24" color="#409EFF"><Reading /></el-icon>
        <h2>论文分析工作台</h2>
      </div>
    </template>

      <el-alert
        type="info"
        show-icon
        style="margin-bottom: 20px"
      >
        <template #title>
          功能介绍
        </template>
        在此页面您可以对已上传的论文进行智能分析。选择一篇论文后，可以生成摘要、进行深度分析或与其他论文进行对比。
      </el-alert>

      <el-row :gutter="20">
        <el-col :span="8">
          <el-card>
            <template #header>
              <div class="section-title">
                <el-icon><FolderOpened /></el-icon>
                选择论文
              </div>
            </template>

            <div class="paper-list">
              <el-input
                v-model="searchKeyword"
                placeholder="搜索论文..."
                style="margin-bottom: 15px"
                @keyup.enter="searchPapers"
              >
                <template #prefix>
                  <el-icon><Search /></el-icon>
                </template>
              </el-input>

              <el-select
                v-model="selectedPaperId"
                placeholder="请选择论文"
                style="width: 100%"
                size="large"
                filterable
                @change="handlePaperSelect"
              >
                <el-option
                  v-for="paper in papers"
                  :key="paper.id"
                  :label="paper.title"
                  :value="paper.id"
                >
                  <div class="paper-option">
                    <div class="paper-option-title">{{ paper.title }}</div>
                    <div class="paper-option-meta">
                      <span>{{ paper.authors || '未知作者' }}</span>
                      <span v-if="paper.publication_year">{{ paper.publication_year }}</span>
                    </div>
                  </div>
                </el-option>
              </el-select>

              <div class="paper-preview" v-if="selectedPaper">
                <el-divider>论文信息</el-divider>
                <el-descriptions :column="1" border size="small">
                  <el-descriptions-item label="标题">
                    {{ selectedPaper.title }}
                  </el-descriptions-item>
                  <el-descriptions-item label="作者">
                    {{ selectedPaper.authors || '未知' }}
                  </el-descriptions-item>
                  <el-descriptions-item label="年份">
                    {{ selectedPaper.publication_year || '未知' }}
                  </el-descriptions-item>
                  <el-descriptions-item label="关键词">
                    {{ selectedPaper.keywords || '未知' }}
                  </el-descriptions-item>
                </el-descriptions>

                <div class="action-buttons" style="margin-top: 15px">
                  <el-button
                    type="primary"
                    @click="goToDetail"
                    style="width: 100%"
                  >
                    进入详情页面
                  </el-button>
                </div>
              </div>
            </div>
          </el-card>
        </el-col>

        <el-col :span="16">
          <el-card>
            <template #header>
              <div class="section-title">
                <el-icon><MagicStick /></el-icon>
                快速操作
              </div>
            </template>

            <el-empty v-if="!selectedPaperId" description="请先选择一篇论文" />

            <template v-else>
              <el-row :gutter="20">
                <el-col :span="12">
                  <el-card
                    class="action-card"
                    shadow="hover"
                    @click="goToSummary"
                  >
                    <div class="action-icon" style="background-color: #409EFF20">
                      <el-icon :size="40" color="#409EFF"><Document /></el-icon>
                    </div>
                    <h3>生成摘要</h3>
                    <p>自动提取论文核心要点，生成标准摘要、详细摘要或结构化摘要</p>
                    <el-tag type="primary">推荐使用</el-tag>
                  </el-card>
                </el-col>
                <el-col :span="12">
                  <el-card
                    class="action-card"
                    shadow="hover"
                    @click="goToAnalysis"
                  >
                    <div class="action-icon" style="background-color: #67C23A20">
                      <el-icon :size="40" color="#67C23A"><DataAnalysis /></el-icon>
                    </div>
                    <h3>深度分析</h3>
                    <p>多维度分析论文方法、贡献、局限性和未来研究方向</p>
                    <el-tag type="success">深度分析</el-tag>
                  </el-card>
                </el-col>
                <el-col :span="12" style="margin-top: 20px">
                  <el-card
                    class="action-card"
                    shadow="hover"
                    @click="goToQA"
                  >
                    <div class="action-icon" style="background-color: #E6A23C20">
                      <el-icon :size="40" color="#E6A23C"><ChatDotRound /></el-icon>
                    </div>
                    <h3>智能问答</h3>
                    <p>基于论文内容进行智能问答，快速获取关键信息</p>
                    <el-tag type="warning">互动体验</el-tag>
                  </el-card>
                </el-col>
                <el-col :span="12" style="margin-top: 20px">
                  <el-card
                    class="action-card"
                    shadow="hover"
                    @click="goToComparison"
                  >
                    <div class="action-icon" style="background-color: #F56C6C20">
                      <el-icon :size="40" color="#F56C6C"><Share /></el-icon>
                    </div>
                    <h3>对比分析</h3>
                    <p>与其他论文进行对比，发现异同点，生成研究综述</p>
                    <el-tag type="danger">多论文对比</el-tag>
                  </el-card>
                </el-col>
              </el-row>
            </template>
          </el-card>

          <el-card style="margin-top: 20px">
            <template #header>
              <div class="section-title">
                <el-icon><InfoFilled /></el-icon>
                分析功能说明
              </div>
            </template>

            <el-collapse>
              <el-collapse-item title="摘要生成" name="summary">
                <p>支持三种摘要类型：</p>
                <ul>
                  <li><strong>标准摘要</strong>：简洁概括论文核心内容（300-500字）</li>
                  <li><strong>详细摘要</strong>：深入分析研究背景、方法、结果和结论</li>
                  <li><strong>结构化摘要</strong>：按照学术论文标准结构进行拆解</li>
                </ul>
              </el-collapse-item>
              <el-collapse-item title="深度分析" name="deep">
                <p>多维度分析包括：</p>
                <ul>
                  <li><strong>结构分析</strong>：评估论文组织结构和逻辑清晰度</li>
                  <li><strong>方法分析</strong>：评价研究方法的创新性和科学性</li>
                  <li><strong>贡献分析</strong>：提炼论文的主要学术贡献</li>
                  <li><strong>局限性分析</strong>：识别研究的不足之处</li>
                  <li><strong>未来方向</strong>：探索可能的研究拓展方向</li>
                </ul>
              </el-collapse-item>
              <el-collapse-item title="对比分析" name="comparison">
                <p>对比分析功能：</p>
                <ul>
                  <li><strong>综合对比</strong>：从研究目标、方法、结果等多维度对比</li>
                  <li><strong>方法对比</strong>：专注于研究方法的对比分析</li>
                  <li><strong>结果对比</strong>：对比实验结果和发现</li>
                  <li><strong>文献综述</strong>：自动生成多篇论文的综述</li>
                </ul>
              </el-collapse-item>
            </el-collapse>
          </el-card>
        </el-col>
      </el-row>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { paperApi } from '@/api'

const router = useRouter()

const papers = ref([])
const searchKeyword = ref('')
const selectedPaperId = ref(null)

const selectedPaper = computed(() => {
  return papers.value.find(p => p.id === selectedPaperId.value)
})

const fetchPapers = async () => {
  try {
    const response = await paperApi.getAll()
    papers.value = response.data
  } catch (error) {
    console.error('Failed to fetch papers:', error)
  }
}

const searchPapers = async () => {
  if (!searchKeyword.value.trim()) {
    await fetchPapers()
    return
  }

  try {
    const response = await paperApi.search(searchKeyword.value.trim())
    papers.value = response.data
  } catch (error) {
    console.error('Failed to search papers:', error)
  }
}

const handlePaperSelect = () => {
  // 选择论文后的逻辑
}

const goToDetail = () => {
  if (selectedPaperId.value) {
    router.push(`/papers/${selectedPaperId.value}`)
  }
}

const goToSummary = () => {
  if (selectedPaperId.value) {
    router.push(`/papers/${selectedPaperId.value}#summary`)
  }
}

const goToAnalysis = () => {
  if (selectedPaperId.value) {
    router.push(`/papers/${selectedPaperId.value}#analysis`)
  }
}

const goToQA = () => {
  if (selectedPaperId.value) {
    router.push(`/papers/${selectedPaperId.value}#qa`)
  }
}

const goToComparison = () => {
  router.push('/comparison')
}

onMounted(() => {
  fetchPapers()
})
</script>

<style scoped>
.analysis-container {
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

.section-title {
  display: flex;
  align-items: center;
  gap: 8px;
  font-weight: 600;
}

.paper-option-title {
  font-weight: 500;
  color: #303133;
  margin-bottom: 4px;
}

.paper-option-meta {
  font-size: 12px;
  color: #909399;
  display: flex;
  gap: 10px;
}

.action-card {
  cursor: pointer;
  transition: all 0.3s;
  height: 100%;
}

.action-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.action-icon {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 15px;
}

.action-card h3 {
  text-align: center;
  margin: 0 0 10px;
  font-size: 16px;
}

.action-card p {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  margin-bottom: 10px;
}

.action-card .el-tag {
  display: block;
  text-align: center;
}
</style>
