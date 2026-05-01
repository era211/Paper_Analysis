<template>
  <div class="papers-container">
    <el-card>
      <template #header>
      <div class="card-header">
        <el-icon :size="24" color="#409EFF"><FolderOpened /></el-icon>
        <h2>论文管理</h2>
        <div class="header-actions">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索论文..."
            style="width: 300px"
            @keyup.enter="handleSearch"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" @click="handleUpload">
            <el-icon><Upload /></el-icon>
            上传论文
          </el-button>
        </div>
      </div>
    </template>

      <el-table
        v-loading="loading"
        :data="papers"
        style="width: 100%"
        @selection-change="handleSelectionChange"
      >
        <el-table-column type="selection" width="55" />
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="标题" min-width="300">
          <template #default="scope">
            <el-link type="primary" @click="handleView(scope.row)">
              {{ scope.row.title }}
            </el-link>
          </template>
        </el-table-column>
        <el-table-column prop="authors" label="作者" width="200" show-overflow-tooltip />
        <el-table-column prop="publication_year" label="年份" width="100" />
        <el-table-column prop="keywords" label="关键词" width="200" show-overflow-tooltip />
        <el-table-column prop="created_at" label="上传时间" width="180">
          <template #default="scope">
            {{ formatDate(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="250" fixed="right">
          <template #default="scope">
            <el-button type="primary" link @click="handleView(scope.row)">
              查看
            </el-button>
            <el-button type="primary" link @click="handleDownload(scope.row)">
              下载
            </el-button>
            <el-button type="danger" link @click="handleDelete(scope.row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container" v-if="papers.length > 0">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchPapers"
          @current-change="fetchPapers"
        />
      </div>
    </el-card>

    <el-dialog v-model="uploadDialogVisible" title="上传论文" width="500px">
      <el-upload
        class="upload-demo"
        drag
        :auto-upload="false"
        :limit="1"
        accept=".pdf"
        :on-change="handleFileChange"
        :on-exceed="handleExceed"
      >
        <el-icon class="el-icon--upload"><UploadFilled /></el-icon>
        <div class="el-upload__text">
          将文件拖到此处，或<em>点击上传</em>
        </div>
        <template #tip>
          <div class="el-upload__tip">
            只能上传PDF文件，且不超过50MB
          </div>
        </template>
      </el-upload>
      <template #footer>
        <el-button @click="uploadDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitUpload" :loading="uploading">
          确认上传
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { usePapersStore } from '@/stores/papers'
import { paperApi } from '@/api'

const router = useRouter()
const papersStore = usePapersStore()

const papers = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const searchKeyword = ref('')
const selectedPapers = ref([])
const uploadDialogVisible = ref(false)
const uploading = ref(false)
const selectedFile = ref(null)

const fetchPapers = async () => {
  loading.value = true
  try {
    const response = await paperApi.getAll({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    })
    papers.value = response.data
    total.value = response.data.length
  } finally {
    loading.value = false
  }
}

const handleUpload = () => {
  uploadDialogVisible.value = true
}

const handleFileChange = (file) => {
  selectedFile.value = file.raw
}

const handleExceed = () => {
  ElMessage.warning('只能上传一个文件')
}

const submitUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.warning('请选择要上传的文件')
    return
  }

  uploading.value = true
  try {
    await papersStore.uploadPaper(selectedFile.value)
    ElMessage.success('上传成功')
    uploadDialogVisible.value = false
    selectedFile.value = null
    await fetchPapers()
  } finally {
    uploading.value = false
  }
}

const handleSearch = async () => {
  if (!searchKeyword.value.trim()) {
    await fetchPapers()
    return
  }

  loading.value = true
  try {
    const response = await paperApi.search(searchKeyword.value.trim())
    papers.value = response.data
    total.value = response.data.length
  } finally {
    loading.value = false
  }
}

const handleSelectionChange = (selection) => {
  selectedPapers.value = selection
}

const handleView = (row) => {
  router.push(`/papers/${row.id}`)
}

const handleDownload = async (row) => {
  try {
    const response = await paperApi.download(row.id)
    const blob = new Blob([response.data], { type: 'application/pdf' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = row.file_name || 'paper.pdf'
    document.body.appendChild(link)
    link.click()
    document.body.removeChild(link)
    window.URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error('下载失败')
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定要删除这篇论文吗？此操作不可恢复。',
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await papersStore.deletePaper(row.id)
    ElMessage.success('删除成功')
    await fetchPapers()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  return new Date(dateStr).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchPapers()
})
</script>

<style scoped>
.papers-container {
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

.header-actions {
  margin-left: auto;
  display: flex;
  gap: 10px;
}

.pagination-container {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.upload-demo {
  width: 100%;
}
</style>
