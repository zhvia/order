<template>
  <el-card>
    <template #header>
      <div class="header">
        <span>客户管理</span>
        <el-button type="primary" @click="openCreate">
          新增客户
        </el-button>
      </div>
    </template>

    <el-table
      :data="list"
      border
      stripe
      :row-class-name="rowClass"
    >
      <el-table-column prop="name" label="客户名称" />
      <el-table-column prop="contact_person" label="联系人" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="address" label="地址" />
      <el-table-column prop="payment_method" label="付款方式" />
      <el-table-column prop="level" label="等级" />
      <el-table-column prop="total_amount" label="消费总额" />

      <!-- 管理员才能看到 -->
      <el-table-column
        v-if="user.is_superuser"
        prop="employee_name"
        label="所属员工"
      />

      <el-table-column
        v-if="user.is_superuser"
        label="操作"
        width="120"
      >
        <template #default="{ row }">
          <el-button
            size="small"
            type="primary"
            @click="openEdit(row)"
          >
            编辑
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新建 / 编辑客户 -->
    <el-dialog
      v-model="dialogVisible"
      :title="form.id ? '编辑客户' : '新增客户'"
      width="500px"
    >
      <el-form :model="form" label-width="90px">
        <el-form-item label="客户名称">
          <el-input v-model="form.name" />
        </el-form-item>

        <el-form-item label="联系人">
          <el-input v-model="form.contact_person" />
        </el-form-item>

        <el-form-item label="电话">
          <el-input v-model="form.phone" />
        </el-form-item>

        <el-form-item label="地址">
          <el-input v-model="form.address" />
        </el-form-item>

        <el-form-item label="付款方式">
          <el-input v-model="form.payment_method" />
        </el-form-item>

        <el-form-item label="等级">
          <el-select v-model="form.level">
            <el-option label="A级" value="A" />
            <el-option label="B级" value="B" />
            <el-option label="C级" value="C" />
          </el-select>
        </el-form-item>

        <!-- 只有管理员可以改所属员工 -->
        <el-form-item
          v-if="user.is_superuser"
          label="所属员工"
        >
          <el-select v-model="form.employee">
            <el-option
              v-for="e in employees"
              :key="e.id"
              :label="e.name"
              :value="e.id"
            />
          </el-select>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible=false">取消</el-button>
        <el-button type="primary" @click="submit">
          保存
        </el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/api/request'
import user from '@/store/user'
import { ElMessage } from 'element-plus'

const list = ref([])
const dialogVisible = ref(false)
const employees = ref([])

const form = ref({
  id: null,
  name: '',
  contact_person: '',
  phone: '',
  address: '',
  payment_method: '',
  level: 'C',
  employee: null
})

/* 行高亮：有完成订单 */
const rowClass = ({ row }) => {
  return row.has_done_order ? 'row-done' : ''
}

const loadList = async () => {
  const res = await request.get('/customers/')
  list.value = res.data
}

const loadEmployees = async () => {
  if (user.is_superuser) {
    const res = await request.get('/employees/')
    employees.value = res.data
  }
}

onMounted(() => {
  loadList()
  loadEmployees()
})

const openCreate = () => {
  form.value = {
    id: null,
    name: '',
    contact_person: '',
    phone: '',
    address: '',
    payment_method: '',
    level: 'C',
    employee: null
  }
  dialogVisible.value = true
}

const openEdit = (row) => {
  form.value = { ...row }
  dialogVisible.value = true
}

const submit = async () => {
  if (form.value.id) {
    await request.put(`/customers/${form.value.id}/`, form.value)
    ElMessage.success('修改成功')
  } else {
    await request.post('/customers/', form.value)
    ElMessage.success('创建成功')
  }
  dialogVisible.value = false
  loadList()
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

/* 有完成订单的客户高亮 */
.row-done td {
  background-color: #f0f9eb !important;
}
</style>
