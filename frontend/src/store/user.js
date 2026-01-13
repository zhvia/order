import { reactive } from 'vue'

const STORAGE_KEY = 'user'

const user = reactive({
  id: null,
  username: '',
  is_staff: false,
  is_superuser: false
})

// 初始化（页面刷新时自动恢复）
const savedUser = localStorage.getItem(STORAGE_KEY)
if (savedUser) {
  Object.assign(user, JSON.parse(savedUser))
}

export function setUser(data) {
  user.id = data.id
  user.username = data.username
  user.is_staff = data.is_staff
  user.is_superuser = data.is_superuser

  localStorage.setItem(STORAGE_KEY, JSON.stringify(user))
}

export function getUser() {
  return user
}

export function clearUser() {
  user.id = null
  user.username = ''
  user.is_staff = false
  user.is_superuser = false

  localStorage.removeItem(STORAGE_KEY)
}
export default user