<template>
  <el-card>
    <template #header>
      <div class="header">
        <span>员工管理</span>
        <el-button type="primary" @click="openCreate">
          新增员工
        </el-button>
      </div>
    </template>

    <el-table :data="list" border stripe>
      <el-table-column prop="name" label="姓名" />
      <el-table-column prop="phone" label="电话" />
      <el-table-column prop="position" label="职位" />
      <el-table-column prop="user_name" label="帐号" />
      <el-table-column label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.is_active ? 'success' : 'danger'">
            {{ row.is_active ? '正常' : '禁用' }}
          </el-tag>
        </template>
      </el-table-column>

      <el-table-column label="操作" width="260">
        <template #default="{ row }">
        <el-button size="small" @click="openEdit(row)">编辑</el-button>

          <el-button
            size="small"
            type="warning"
            @click="openReset(row)"
          >
            重置密码
          </el-button>

          <el-button
            v-if="row.is_active"
            size="small"
            type="danger"
            @click="disable(row)"
          >
            禁用
          </el-button>

          <el-button
            v-else
            size="small"
            type="success"
            @click="enable(row)"
          >
            解禁
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新建员工 -->
    <el-dialog v-model="createVisible" title="新增员工" width="450px">
      <el-form :model="createForm" label-width="80px" :rules="rules"  ref="formRef">
        <el-form-item label="姓名" prop="name"> 
          <el-input v-model="createForm.name" />
        </el-form-item>
        <el-form-item label="电话" prop="phone">
          <el-input v-model="createForm.phone" />
        </el-form-item>
        <el-form-item label="职位" prop="position">
          <el-input v-model="createForm.position" />
        </el-form-item>
        <el-form-item label="账号" prop="username">
          <el-input v-model="createForm.username" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="createForm.password" type="password" />
        </el-form-item>
    
        <el-form-item label="确认密码" prop="re_password">
          <el-input v-model="createForm.re_password" type="password"/>
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="createVisible=false">取消</el-button>
        <el-button type="primary" @click="create">
          创建
        </el-button>
      </template>
    </el-dialog>

        <el-dialog v-model="editVisible" title="编辑员工">
      <el-form :model="editForm">
        <el-form-item label="姓名">
          <el-input v-model="editForm.name" />
        </el-form-item>
        <el-form-item label="电话">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="职位">
          <el-input v-model="editForm.position" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editVisible=false">取消</el-button>
        <el-button type="primary" @click="saveEdit">保存</el-button>
      </template>
    </el-dialog>

    <!-- 重置密码 -->
    <el-dialog v-model="pwdVisible" title="重置密码" width="400px">
      <el-form label-width="90px">
        <el-form-item label="新密码">
          <el-input v-model="pwd1" type="password" />
        </el-form-item>
        <el-form-item label="确认密码">
          <el-input v-model="pwd2" type="password" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="pwdVisible=false">取消</el-button>
        <el-button type="primary" @click="resetPwd">
          确认
        </el-button>
      </template>
    </el-dialog>
  </el-card>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/api/request'
import user from '@/store/user'
import { ElMessage, ElMessageBox } from 'element-plus'

/* 权限保护 */
if (!user.is_staff) {
  ElMessage.error('无权限访问')
  throw new Error('permission denied')
}

const list = ref([])

const createVisible = ref(false)
const editVisible = ref(false)
const pwdVisible = ref(false)

const currentId = ref(null)
const pwd1 = ref('')
const pwd2 = ref('')

const createForm = ref({
  name: '',
  phone: '',
  position: '',
  username: '',
  password: '',
  re_password: '',
})
const formRef = ref(null)

const rules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  phone: [
    { required: true, message: '请输入手机号', trigger: ['blur', 'change'] },
    {
      pattern: /^1[3-9]\d{9}$/,
      message: '请输入正确的手机号',
      trigger: ['blur', 'change']
    }
  ],
  username: [{ required: true, message: '请输入账号', trigger: 'blur' }],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 8, message: '密码长度最少8位', trigger: 'blur' }
  ],
  re_password: [
    { required: true, message: '请在此输入密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== createForm.value.password) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

const editForm = ref({})

const loadList = async () => {
  const res = await request.get('/employees/')
  list.value = res.data
}

onMounted(loadList)

/* 新建员工 */
const openCreate = () => {
  createVisible.value = true
}

const openEdit = row => {
  currentId.value = row.id
  editForm.value = { ...row }
  editVisible.value = true
}

const create = async () => {
  formRef.value.validate(async (valid) => {
    console.log('ssssssssss', valid)
    if (valid) {
      await request.post('/employees/', createForm.value)
      ElMessage.success('创建成功')
      createVisible.value = false
      loadList()
    } else {
      console.log('验证失败！')
      return false
    }
  })
  
}

const saveEdit = async () => {
  await request.put(`/employees/${currentId.value}/`, editForm.value)
  ElMessage.success('保存成功')
  editVisible.value = false
  loadList()
}


/* 禁用 / 解禁 */
const disable = async (row) => {
  await request.post(`/employees/${row.id}/disable/`)
  ElMessage.success('员工已禁用')
  loadList()
}

const enable = async (row) => {
  await request.post(`/employees/${row.id}/enable/`)
  ElMessage.success('员工已解禁')
  loadList()
}

/* 重置密码 */
const openReset = (row) => {
  currentId.value = row.id
  pwd1.value = ''
  pwd2.value = ''
  pwdVisible.value = true
}

const resetPwd = async () => {
  if (pwd1.value !== pwd2.value) {
    ElMessage.error('两次密码不一致')
    return
  }
  await request.post(
    `/employees/${currentId.value}/reset_password/`,
    { password: pwd1.value }
  )
  ElMessage.success('密码已重置')
  pwdVisible.value = false
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
</style>
