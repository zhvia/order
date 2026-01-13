<template>
  <el-card>
    <template #header>
      <div class="header">
        <span>订单列表</span>
        <el-button type="primary" @click="goCreate">
          新建订单
        </el-button>
      </div>
    </template>

    <el-table
      :data="orders"
      border
      stripe
      :row-class-name="rowClass"
    >
      <el-table-column prop="order_no" label="订单号" width="160" />
      <el-table-column prop="product" label="产品"/>
      <el-table-column prop="price" label="价格"/>
      <el-table-column prop="quantity" label="数量"/>

      <el-table-column prop="customer" label="客户" />

      <el-table-column label="下单员工">
        <template #default="{ row }">
          {{ row.employee || '-' }}
        </template>
      </el-table-column>

      <el-table-column label="状态" width="120">
        <template #default="{ row }">
          <el-tag :type="statusType(row.status)">
            {{ statusText(row.status) }}
          </el-tag>
        </template>
      </el-table-column>

      <el-table-column label="附件">
        <template #default="{ row }">
          <el-space v-if="row.attachments && row.attachments.length">
            <el-button
              v-for="file in row.attachments"
              :key="file.id"
              link
              type="primary"
              @click="preview(file)"
            >
              {{ file.name }}
            </el-button>
          </el-space>
          <span v-else>-</span>
        </template>
      </el-table-column>

      <el-table-column label="操作" width="260">
        <template #default="{ row }">
          <el-button
            size="small"
            :disabled="isPending(row)"
            @click="edit(row.id)"
          >
            编辑
          </el-button>

          <el-button
            size="small"
            type="success"
            :disabled="!canSubmit(row)"
            @click="submit(row.id)"
          >
            提交审核
          </el-button>

          <el-button
            size="small"
            type="danger"
            :disabled="isPending(row)"
            @click="remove(row.id)"
          >
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/api/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const orders = ref([])

const load = async () => {
  const res = await request.get('/orders/')
  orders.value = res.data
}

/* ================= 状态判断 ================= */

const isPending = row => row.status === 'pending'

const canSubmit = row =>
  row.status === 'draft' || row.status === 'rejected'

const statusText = s => ({
  draft: '草稿',
  pending: '审核中',
  approved: '已完成',
  rejected: '已驳回'
}[s] || s)

const statusType = s => ({
  draft: '',
  pending: 'warning',
  approved: 'success',
  rejected: 'danger'
}[s] || '')

/* ================= 行样式 ================= */

const rowClass = ({ row }) =>
  row.status === 'pending' ? 'row-pending' : ''

/* ================= 操作 ================= */

const goCreate = () => {
  window.location.href = '/orders/create'
}

const edit = id => {
  window.location.href = `/orders/edit/${id}`
}

const submit = async id => {
  await request.post(`/orders/${id}/submit/`)
  ElMessage.success('已提交审核')
  load()
}

const remove = id => {
  ElMessageBox.confirm('确认删除该订单？', '提示')
    .then(async () => {
      await request.delete(`/orders/${id}/`)
      ElMessage.success('删除成功')
      load()
    })
}

/* ================= 附件预览 ================= */

const preview = file => {
  const url = file.file
  if (!url) return

  const ext = url.split('.').pop().toLowerCase()

  if (ext === 'pdf') {
    window.open(url)
  } else if (['jpg', 'jpeg', 'png'].includes(ext)) {
    window.open(url)
  } else if (['doc', 'docx'].includes(ext)) {
    window.open(
      `https://view.officeapps.live.com/op/view.aspx?src=${encodeURIComponent(url)}`
    )
  } else {
    window.open(url)
  }
}

onMounted(load)
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.row-pending {
  background-color: #f5f7fa;
}
</style>
