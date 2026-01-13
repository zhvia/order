<template>
  <div class="order-create">
    <el-card class="page-card">
      <template #header>
        <div class="card-header">
          <span>{{ isEdit ? '编辑订单' : '新建订单' }}</span>
        </div>
      </template>

      <el-form
        :model="form"
        :rules="rules"
        ref="formRef"
        label-width="100px"
      >

        <!-- 一、订单基础信息 -->
        <el-divider content-position="left">订单信息</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="订单号" prop="order_no">
              <el-input v-model="form.order_no" placeholder="自动生成 / 手填" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="客户" prop="customer">
              <el-select v-model="form.customer" placeholder="选择客户" style="width:100%">
                <el-option
                  v-for="c in customers"
                  :key="c.id"
                  :label="c.name"
                  :value="c.id"
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
          <el-form-item
          v-if="user.is_superuser"
          label="员工"
          prop="employees"
        >
          <el-select v-model="form.employee" placeholder="选择员工">
            <el-option
              v-for="e in employees"
              :key="e.id"
              :label="e.name"
              :value="e.id"
            />
          </el-select>
        </el-form-item>
          </el-col>
        </el-row>

        <!-- 二、产品信息 -->
        <el-divider content-position="left">产品信息</el-divider>
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="产品名称" prop="product">
              <el-input v-model="form.product" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="数量" prop="quantity">
              <el-input-number v-model="form.quantity" :min="1" style="width:100%" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="单价" prop="price">
              <el-input-number
                v-model="form.price"
                :min="0"
                :precision="2"
                style="width:100%"
              />
            </el-form-item>
          </el-col>
        </el-row>

        <el-divider content-position="left">附件</el-divider>
        <el-form-item label="订单附件" prop="attachments">
            <el-upload
              action="#"
              :auto-upload="false"
              :on-preview="handleClick"
              :on-change="handleFileChange"
              :on-remove="handleRemove"
              :file-list="fileList"
              :limit="10"               
              list-type="text"           
              accept=".pdf,.jpg,.jpeg,.png,.gif,.doc,.docx"
            >
              <el-button type="primary">选择文件</el-button>
              <template #tip>
                <div class="el-upload__tip">
                  支持 PDF、图片（jpg/png/gif）、Word（doc/docx），最多10个文件
                </div>
              </template>
            </el-upload>
  
          </el-form-item>

        <el-divider />
        <el-form-item>
          <el-button type="primary" @click="submit">
            {{ isEdit ? '保存修改' : '提交审批' }}
          </el-button>
          <el-button @click="router.back()">取消</el-button>
        </el-form-item>

      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import axios from '@/api/request'
import user from '@/store/user'


const route = useRoute()
const router = useRouter()

const formRef = ref(null)
const isEdit = computed(() => !!route.params.id)
const customers = ref([])
const employees = ref([])
const fileList = ref([])
const backend_attachment_list = ref([])
const pdfUrl = ref('')

const attachments = ref([])

const getFileType = (file) => {
  const ext = file.name.split('.').pop().toLowerCase()
  const mime = file.type.toLowerCase()

  if (ext === 'pdf' || mime === 'application/pdf') {
    return { value: 'pdf', text: 'PDF' }
  }
  if (['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'].includes(ext) || mime.startsWith('image/')) {
    return { value: 'image', text: '图片' }
  }
  if (['doc', 'docx'].includes(ext) || mime.includes('word') || mime === 'application/msword' || mime === 'application/vnd.openxmlformats-officedocument.wordprocessingml.document') {
    return { value: 'word', text: 'Word' }
  }
  return { value: 'other', text: '其他' }
}
const handleFileChange = (file, fileListAll) => {
  // 更新 el-upload 显示列表
  console.log(file, 'aaaaaaaaaaaaaa');
  fileList.value = fileListAll
  console.log(fileList.value, 'fileList.value');

  // 处理新添加的文件
  const newFile = file.raw   // 真正的 File 对象
  if (!newFile) return

  const { value: file_type, text: file_type_text } = getFileType(newFile)

  // 存入 attachments 数组（后续提交用）
  attachments.value.push({
    name: newFile.name,
    file: newFile,       
    file_type,
    file_type_text,          
  })

}

// 删除文件时同步清理
const handleRemove = (file, fileListAll) => {
  fileList.value = fileListAll
  console.log(file.name, 'file.namefile.name');
  console.log(attachments, 'attachmentsattachmentsattachments');
  // 从 attachments 移除对应项（用 name 或 uid 匹配）
  const index = attachments.value.findIndex(item => item.name === file.name)
  if (index !== -1) {
    attachments.value.splice(index, 1)
  }
}

// 点击切换预览
const handleClick= (file) => {
  console.log('aa',  file.url)
  if (file.url) {
    window.open(file.url)
    return
  }
}

const initAttachments = (attachments_data) => {
  fileList.value = attachments_data.map(item => ({
    uid: item.id,
    name: item.name,
    url: item.file,
    status: 'success',
    file_type: item.file_type
  }))
  attachments.value = attachments_data.map(item => ({
    uid: item.id,
    name: item.name,
    url: item.file,
    status: 'success',
    file_type: item.file_type
  }))
}

const form = reactive({
  order_no: '',
  customer: '',
  product: '',
  quantity: 1,
  price: 0,
  employee: '',
  attachments: []
})

const rules = {
  customer: [{ required: true, message: '请选择客户', trigger: 'change' }],
  product: [{ required: true, message: '请输入产品名称', trigger: 'blur' }]
}

const submit = () => {
      formRef.value.validate(async valid => {
        if (!valid) return

        const data = new FormData()                                      
        Object.keys(form).forEach(k => {
          if (form[k] !== null && k!=='attachments') data.append(k, form[k])
        })

       attachments.value.forEach((item, index) => {
         if(!item.url){
            data.append(`files[${index}]`, item.file)

            data.append(
            `files[${index}]`,
            JSON.stringify({
              name: item.name,
              file_type: item.file_type,
            })
          )
        } 
        else{
          backend_attachment_list.value.push(item)
        }
        })

    if (isEdit.value) {
      data.append('attachments', JSON.stringify(backend_attachment_list.value))
      await axios.put(`/orders/${route.params.id}/`, data)
      ElMessage.success('订单更新成功')
    } else {
      
      await axios.post('/orders/', data)
      ElMessage.success('订单已提交审批')
    }

    router.push('/orders')
  })
}

onMounted(async () => {
  const user = JSON.parse(localStorage.getItem('user'))
  form.employee_name = user?.username || ''

  const res = await axios.get('/customers/')
  customers.value = res.data

  const employee_res = await axios.get('/employees/')
  employees.value = employee_res.data

  if (isEdit.value) {
    const res = await axios.get(`/orders/${route.params.id}/`)
    Object.assign(form, res.data)
    initAttachments(res.data.attachments)
  }
})
</script>

<style scoped>
.order-create {
  padding: 24px;
}

.page-card {
  max-width: 1100px;
  margin: auto;
}

.card-header {
  font-size: 18px;
  font-weight: 600;
}

.pdf-preview {
  margin-top: 16px;
  height: 400px;
  border: 1px solid #eee;
}

.pdf-preview iframe {
  width: 100%;
  height: 100%;
  border: none;
}
</style>
