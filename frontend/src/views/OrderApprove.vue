<template>
  <el-card>
  <el-table :data="orders">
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
    <el-table-column label="操作">
      <template #default="{ row }">
        <el-button size="small" @click="order_view(row.id)">查看</el-button>
        <el-button size="small" type="success" @click="approve(row.id)">通过</el-button>
        <el-button size="small" type="danger" @click="reject(row.id)">驳回</el-button>
      </template>
    </el-table-column>
  </el-table>
  </el-card>
</template>

<script setup>
import request from '@/api/request'
import { ref, onMounted } from 'vue'

const orders = ref([])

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

const load = async () => {
  const res = await request.get('orders/pending')
  orders.value = res.data.filter(o => o.status === 'pending')
}

const approve = async id => {
  await request.post(`orders/${id}/approve/`)
  load()
}

const order_view = async id => {
  await request.post(`orders/${id}/view/`)
  load()
}

const reject = async id => {
  await request.post(`orders/${id}/reject/`)
  load()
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
