<script setup>
import { RouterView, useRoute } from 'vue-router'
import { ref, computed } from 'vue'
import { ElConfigProvider, ElMessage } from 'element-plus'
import { Menu as IconMenu, Setting, Expand, Fold, Moon, Sunny } from '@element-plus/icons-vue'
import zhCn from 'element-plus/dist/locale/zh-cn.mjs'

const isDark = ref(false)
const isCollapsed = ref(false)
const route = useRoute()

const toggleTheme = () => {
  isDark.value = !isDark.value
  if (isDark.value) {
    document.documentElement.classList.add('dark')
  } else {
    document.documentElement.classList.remove('dark')
  }
  ElMessage.success(isDark.value ? '已切换为暗色模式' : '已切换为亮色模式')
}

const breadcrumbItems = computed(() => {
  return route.matched
    .filter(item => item.meta && item.meta.title)
    .map(item => ({
      path: item.path,
      title: item.meta.title
    }))
})
</script>

<template>
  <el-config-provider :locale="zhCn">
    <el-container class="main-container">
      <el-aside :width="isCollapsed ? '64px' : '200px'" class="sidebar">
        <div class="logo-container">
          <img src="/favicon.ico" alt="Logo" class="logo-img">
          <span v-if="!isCollapsed" class="logo-text">Auto Order</span>
        </div>
        <el-menu
          :default-active="route.path"
          class="el-menu-vertical-demo"
          :collapse="isCollapsed"
          router
        >
          <el-menu-item index="/market">
            <el-icon><icon-menu /></el-icon>
            <template #title>行情</template>
          </el-menu-item>
          <el-menu-item index="/order">
            <el-icon><setting /></el-icon>
            <template #title>下单</template>
          </el-menu-item>
          <el-menu-item index="/strategy">
            <el-icon><setting /></el-icon>
            <template #title>自动策略</template>
          </el-menu-item>
          <el-menu-item index="/order-history">
            <el-icon><setting /></el-icon>
            <template #title>订单历史</template>
          </el-menu-item>
        </el-menu>
      </el-aside>

      <el-container class="content-wrapper">
        <el-header class="header-bar">
          <div class="header-left">
            <el-button @click="isCollapsed = !isCollapsed" text>
              <el-icon>
                <component :is="isCollapsed ? Expand : Fold" />
              </el-icon>
            </el-button>
            <el-breadcrumb separator="/">
              <el-breadcrumb-item v-for="item in breadcrumbItems" :key="item.path" :to="{ path: item.path }">
                {{ item.title }}
              </el-breadcrumb-item>
            </el-breadcrumb>
          </div>
          <div class="header-right">
            <el-button @click="toggleTheme" circle>
              <el-icon>
                <component :is="isDark ? Sunny : Moon" />
              </el-icon>
            </el-button>
          </div>
        </el-header>
        <el-main class="content-main">
          <RouterView />
        </el-main>
      </el-container>
    </el-container>
  </el-config-provider>
</template>

<style scoped>
.main-container {
  height: 100vh;
  display: flex;
}

.sidebar {
  transition: width 0.3s ease;
  display: flex;
  flex-direction: column;
}

.logo-container {
  display: flex;
  align-items: center;
  justify-content: center;
  height: 60px;
  flex-shrink: 0;
}

.logo-img {
  height: 32px;
  width: 32px;
  margin-right: 12px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
  white-space: nowrap;
}

.el-menu-vertical-demo {
  flex-grow: 1;
}

.content-wrapper {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  transition: margin-left 0.3s ease;
}

.header-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  height: 60px;
  flex-shrink: 0;
}

.header-left {
  display: flex;
  align-items: center;
}

.header-right {
  display: flex;
  align-items: center;
}

.content-main {
  flex-grow: 1;
  padding: 20px;
  overflow-y: auto;
}
</style>
