<template>
  <div class="layout">
    <!-- 侧边栏 -->
    <aside class="sidebar">
      <h2 class="logo">OMS</h2>
      <el-menu
        router
        :default-active="$route.path"
        background-color="#001529"
        text-color="#fff"
        active-text-color="#409eff"
        width="219px"
      >
        <el-menu-item index="/orders">订单管理</el-menu-item>
        <el-menu-item index="/customers">客户管理</el-menu-item>

        <el-menu-item
          v-if="user.is_staff"
          index="/orders/approve"
        >
          订单审批
        </el-menu-item>

        <el-menu-item
          v-if="user.is_staff"
          index="/employees"
        >
          员工管理
        </el-menu-item>
      </el-menu>
    </aside>

    <!-- 主区域 -->
    <main class="main">
      <header class="header">
        <span>欢迎，{{ user.username }}</span>
        <el-button type="text" @click="logout">退出</el-button>
      </header>

      <section class="content">
        <router-view />
      </section>
    </main>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { getUser, clearUser } from '@/store/user'

const router = useRouter()
const user = getUser()

const logout = () => {
  clearUser()
  localStorage.removeItem('token')
  router.replace('/login')
}
</script>

<style scoped>
.layout {
  display: flex;
  height: 100vh;
}
.sidebar {
  width: 219px;
  background: #001529;
}
.logo {
  color: #fff;
  text-align: center;
  padding: 13px 0;
}
.main {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.header {
  height: 56px;
  background: #fff;
  border-bottom: 1px solid #eee;
  padding: 0 20px;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.content {
  flex: 1;
  padding: 20px;
  background: #f5f7fa;
}
</style>
