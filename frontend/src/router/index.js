import { createRouter, createWebHistory } from 'vue-router'
import Login from '@/views/Login.vue'
import Layout from '@/views/Layout.vue'

// 页面
import OrderList from '@/views/OrderList.vue'
import OrderCreate from '@/views/OrderCreate.vue'
import OrderApprove from '@/views/OrderApprove.vue'
import CustomerList from '@/views/CustomerList.vue'
import EmployeeList from '@/views/EmployeeList.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login
  },
  {
    path: '/',
    component: Layout,
    redirect: '/orders',
    children: [
      {
        path: 'orders',
        name: 'OrderList',
        component: OrderList
      },
      {
        path: 'orders/create',
        name: 'OrderCreate',
        component: OrderCreate
      },
      {
        path: 'orders/approve',
        name: 'OrderApprove',
        component: OrderApprove
      },
      {
        path: 'orders/edit/:id',
        name: 'OrderEdit',
        component: OrderCreate
      },
      {
        path: 'customers',
        name: 'CustomerList',
        component: CustomerList
      },
      {
        path: 'employees',
        name: 'EmployeeList',
        component: EmployeeList
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

/**
 * 登录守卫
 */
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')

  if (to.path !== '/login' && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
