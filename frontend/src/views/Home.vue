<template>
  <div class="home-container">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="welcome-card">
          <template #header>
          <div class="card-header">
            <el-icon :size="24" color="#409EFF"><MagicStick /></el-icon>
            <h2>欢迎使用AI驱动的科研论文智能阅读与对比分析系统</h2>
          </div>
        </template>
          <div class="welcome-content">
            <p>本系统利用先进的大语言模型技术，为您提供智能的论文阅读、分析和对比功能。</p>
            <el-divider />
            <el-row :gutter="20">
              <el-col :span="6">
                <el-card class="feature-card" shadow="hover">
                  <template #header>
                  <div class="feature-header">
                    <el-icon :size="32" color="#67c23a"><Upload /></el-icon>
                    <span>论文上传</span>
                  </div>
                </template>
                  <p>支持PDF格式论文上传，自动解析文本内容和元数据</p>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card class="feature-card" shadow="hover">
                  <template #header>
                  <div class="feature-header">
                    <el-icon :size="32" color="#409EFF"><Document /></el-icon>
                    <span>智能摘要</span>
                  </div>
                </template>
                  <p>自动生成论文摘要，提取核心要点和研究结论</p>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card class="feature-card" shadow="hover">
                  <template #header>
                  <div class="feature-header">
                    <el-icon :size="32" color="#e6a23c"><DataAnalysis /></el-icon>
                    <span>深度分析</span>
                  </div>
                </template>
                  <p>多维度分析论文方法、贡献和局限性</p>
                </el-card>
              </el-col>
              <el-col :span="6">
                <el-card class="feature-card" shadow="hover">
                  <template #header>
                  <div class="feature-header">
                    <el-icon :size="32" color="#f56c6c"><Share /></el-icon>
                    <span>对比分析</span>
                  </div>
                </template>
                  <p>多论文对比分析，生成研究综述</p>
                </el-card>
              </el-col>
            </el-row>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px">
      <el-col :span="12">
        <el-card>
          <template #header>
          <div class="card-header">
            <el-icon :size="20" color="#409EFF"><FolderOpened /></el-icon>
            <span>快速开始</span>
          </div>
        </template>
          <el-timeline>
            <el-timeline-item timestamp="第一步" placement="top">
              <el-card>
                <h4>上传论文</h4>
                <p>进入论文管理页面，上传您的PDF格式论文</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item timestamp="第二步" placement="top">
              <el-card>
                <h4>生成摘要</h4>
                <p>系统将自动解析论文内容，或手动生成智能摘要</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item timestamp="第三步" placement="top">
              <el-card>
                <h4>深度分析</h4>
                <p>查看论文的方法、贡献和局限性分析</p>
              </el-card>
            </el-timeline-item>
            <el-timeline-item timestamp="第四步" placement="top">
              <el-card>
                <h4>对比分析</h4>
                <p>选择多篇论文进行对比，生成研究综述</p>
              </el-card>
            </el-timeline-item>
          </el-timeline>
        </el-card>
      </el-col>
      <el-col :span="12">
        <el-card>
          <template #header>
          <div class="card-header">
            <el-icon :size="20" color="#409EFF"><InfoFilled /></el-icon>
            <span>系统功能</span>
          </div>
        </template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="PDF解析">
              支持PyMuPDF和pdfplumber两种解析引擎，自动提取文本、标题、作者、摘要等信息
            </el-descriptions-item>
            <el-descriptions-item label="智能摘要">
              支持标准摘要、详细摘要、结构化摘要三种类型，自动提取核心要点
            </el-descriptions-item>
            <el-descriptions-item label="深度分析">
              多维度分析包括结构分析、方法分析、贡献分析、局限性分析
            </el-descriptions-item>
            <el-descriptions-item label="对比分析">
              支持综合对比、方法对比、结果对比，自动生成文献综述
            </el-descriptions-item>
            <el-descriptions-item label="智能问答">
              基于论文内容进行智能问答，快速获取关键信息
            </el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
</script>

<style scoped>
.home-container {
  max-width: 1400px;
  margin: 0 auto;
}

.welcome-card {
  margin-bottom: 20px;
}

.card-header {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 18px;
  font-weight: 600;
}

.welcome-content p {
  font-size: 16px;
  color: #606266;
  line-height: 1.6;
}

.feature-card {
  height: 100%;
  cursor: pointer;
  transition: all 0.3s;
}

.feature-card:hover {
  transform: translateY(-5px);
}

.feature-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;
  font-weight: 600;
}

.feature-card :deep(.el-card__body) {
  text-align: center;
  color: #606266;
}
</style>
