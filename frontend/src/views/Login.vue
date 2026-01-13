<template>
  <div class="login-page">
    <div class="login-container">
      <!-- 左侧系统介绍 -->
      <div class="login-left">
        <h1>企业订单管理系统</h1>
        <p>
          集成订单、客户、开票、审批流程<br />
          提升企业业务协同效率
        </p>
      </div>

      <!-- 右侧登录卡片 -->
      <div class="login-right">
        <el-card class="login-card">
          <h2 class="title">系统登录</h2>

          <el-form :model="form" size="large">
            <el-form-item>
              <el-input
                v-model="form.username"
                placeholder="用户名"
                prefix-icon="User"
              />
            </el-form-item>

            <el-form-item>
              <el-input
                v-model="form.password"
                type="password"
                placeholder="密码"
                show-password
                prefix-icon="Lock"
              />
            </el-form-item>

            <el-button
              type="primary"
              size="large"
              style="width: 100%"
              :loading="loading"
              @click="login"
            >
              登录
            </el-button>
          </el-form>
        </el-card>
      </div>
    </div>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import axios from '@/api/request'

import { setUser } from '@/store/user'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)

const form = reactive({
  username: '',
  password: ''
})

const login = async () => {
  loading.value = true
  try {
    // 1️⃣ 登录
    const res = await axios.post(
      'http://127.0.0.1:8000/api/token/',
      form
    )

    const token = res.data.access
    // localStorage.setItem('token', token)
    localStorage.setItem('token', res.data.access)
    localStorage.setItem('refresh', res.data.refresh)
    // 2️⃣ 获取当前用户
    const userRes = await axios.get(
      'http://127.0.0.1:8000/api/users/me/',
      {
        headers: {
          Authorization: 'Bearer ' + token
        }
      }
    )

    setUser(userRes.data)

    ElMessage.success('登录成功')
    router.replace('/')

  } catch (e) {
    // ⚠️ 只在「token 接口失败」时提示账号密码错误
    if (e.response && e.response.status === 401) {
      ElMessage.error('用户名或密码错误')
    } else {
      ElMessage.error('登录成功，但获取用户信息失败')
      console.error(e)
    }
  } finally {
    loading.value = false
  }
}

</script>

<style scoped>
.login-page {
  width: 100vw;
  height: 100vh;
  background: linear-gradient(135deg, #0f2027, #203a43, #2c5364);
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-container {
  width: 900px;
  height: 480px;
  display: flex;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 20px 40px rgba(0, 0, 0, 0.35);
}

/* 左侧 */
.login-left {
  flex: 1;
  padding: 60px 40px;
  color: #fff;
  background: linear-gradient(160deg, #1f4037, #99f2c8);
}

.login-left h1 {
  font-size: 32px;
  margin-bottom: 20px;
}

.login-left p {
  font-size: 16px;
  line-height: 1.8;
  opacity: 0.9;
}

/* 右侧 */
.login-right {
  flex: 1;
  background: #f5f7fa;
  display: flex;
  align-items: center;
  justify-content: center;
}

.login-card {
  width: 340px;
  border-radius: 8px;
}

.title {
  text-align: center;
  margin-bottom: 30px;
  font-weight: 600;
}
</style>
