
# DeepSearchAgents 项目开发规范指南
为保证代码质量、可维护性、安全性与可扩展性，请在开发过程中严格遵循以下规范。

---

## 一、项目基础信息
| 项 | 说明 |
|----|------|
| **用户工作目录** | `D:\PyCharm\PythonProject\DeepSearchAgents`（所有项目文件均在该目录下操作） |
| **操作系统** | Windows 11 |
| **Shell 环境** | PowerShell |
| **构建工具** | Maven |
| **JDK 版本** | 1.8.0_131 |

---

## 二、项目目录结构
```
D:\PyCharm\PythonProject\DeepSearchAgents
    ├── app                      # 后端核心业务代码目录
    │   ├── agent                # 智能体核心业务逻辑
    │   │   └── subagents        # 子智能体实现模块
    │   ├── api                  # 后端接口层（对应Controller层）
    │   ├── output               # 运行时输出目录（如会话文件），禁止手动修改内部生成文件，无需提交到代码仓库
    │   │   └── session_ac827032-c286-4c56-abca-3a5835eb5969
    │   ├── prompt               # 提示词模板管理模块
    │   ├── ragflow              # 检索增强生成（RAG）业务模块
    │   ├── tools                # 通用工具类、第三方工具集成
    │   ├── updated              # 更新相关临时目录
    │   └── utils                # 项目通用工具方法
    ├── docker                   # 容器化部署配置目录
    │   └── mysql                # 数据库容器配置
    ├── examples                 # 示例代码目录，仅作参考，禁止直接复制到生产代码
    ├── frontend                 # 前端项目代码
    │   └── src
    │       ├── components       # 通用组件
    │       ├── hooks            # 自定义React Hooks
    │       └── lib              # 前端工具库
    └── test                     # 项目测试代码目录（单元测试、集成测试）
```

---

## 三、技术栈要求
- **JDK 版本**：1.8.0_131
- **Spring Boot 版本**：2.x（适配JDK 1.8环境）
- **构建工具**：Maven
- **项目类型**：前后端分离项目，包含后端Java服务、前端资源、测试模块
- **核心依赖**：
  - `spring-boot-starter-web`
  - `spring-boot-starter-data-jpa`
  - `lombok`

---

## 四、分层架构规范
| 层级 | 对应目录/职责说明 | 开发约束与注意事项 |
|------|------------------|--------------------|
| **接口层（Controller）** | 对应`app/api`目录，处理HTTP请求与响应，定义API接口 | 不得直接访问数据库，必须通过Service层调用；入参需做校验 |
| **业务层（Service）** | 对应`app/agent`、`app/ragflow`等业务模块，实现业务逻辑、事务管理与数据校验 | 必须通过Repository层访问数据库；优先返回DTO而非Entity（除非必要） |
| **持久层（Repository）** | 数据库访问与持久化操作 | 继承`JpaRepository`；使用`@EntityGraph`避免N+1查询问题 |
| **实体层（Entity）** | 映射数据库表结构 | 不得直接返回给前端（需转换为DTO）；统一放在`entity`包下 |
| **工具层** | 对应`app/utils`、`app/tools`目录，封装通用方法、第三方集成 | 工具方法需做通用兼容，禁止硬编码业务参数 |

### 接口与实现分离
- 所有业务接口实现类需放在接口所在包下的`impl`子包中。

---

## 五、安全与性能规范
### 输入校验
- 使用`@Valid`与JSR-303校验注解（如`@NotBlank`、`@Size`等）
  > 适配JDK 1.8环境，校验注解位于`javax.validation.constraints.*`
- 禁止手动拼接SQL字符串，防止SQL注入攻击。

### 事务管理
- `@Transactional`注解仅用于**Service层**方法。
- 避免在循环中频繁提交事务，影响性能。

---

## 六、代码风格规范
### 通用命名规范
| 类型 | 命名方式 | 示例 |
|------|----------|------|
| 类名 | UpperCamelCase | `UserServiceImpl` |
| 方法/变量 | lowerCamelCase | `saveUser()` |
| 常量 | UPPER_SNAKE_CASE | `MAX_LOGIN_ATTEMPTS` |

### 类型后缀命名规范（阿里巴巴风格）
| 后缀 | 用途说明 | 示例 |
|------|----------|------|
| DTO | 数据传输对象 | `UserDTO` |
| DO | 数据库实体对象 | `UserDO` |
| BO | 业务逻辑封装对象 | `UserBO` |
| VO | 视图展示对象 | `UserVO` |
| Query | 查询参数封装对象 | `UserQuery` |

### 注释规范
- 所有类、方法、字段需添加**中文Javadoc注释**，说明用途、参数、返回值。
- 复杂业务逻辑需添加行内注释，解释实现思路。
- 前端组件、函数需添加JSDoc注释，统一使用中文描述。

### 实体类简化工具
- 使用Lombok注解替代手动编写getter/setter/构造方法：
  - `@Data`
  - `@NoArgsConstructor`
  - `@AllArgsConstructor`

### 前端代码规范
- 组件名采用`UpperCamelCase`，如`UserSearch.tsx`
- 变量、函数名采用`lowerCamelCase`
- 自定义Hook以`use`开头，如`useSession.ts`
- 样式与逻辑分离，禁止在组件中硬编码复杂样式

---

## 七、扩展性与日志规范
### 接口优先原则
- 所有业务逻辑通过接口定义（如`UserService`），具体实现放在`impl`包中（如`UserServiceImpl`）。

### 日志记录
- 使用`@Slf4j`注解代替`System.out.println`，关键业务节点需打印日志。
- 生产环境禁止打印敏感信息（如用户密码、密钥等）。

### 目录操作规范
- `app/output`目录为运行时自动生成，禁止提交到代码仓库。
- `docker`目录下的配置文件需统一管理，禁止随意修改数据库配置等敏感信息。
- 新增业务模块需在`app`下对应目录创建，禁止在项目根目录随意添加文件。

---

## 八、通用编码原则
| 原则 | 说明 |
|------|------|
| **SOLID** | 高内聚、低耦合，增强可维护性与可扩展性 |
| **DRY** | 避免重复代码，提高复用性 |
| **KISS** | 保持代码简洁易懂 |
| **YAGNI** | 不实现当前不需要的功能 |
| **OWASP** | 防范常见安全漏洞，如SQL注入、XSS等 |

---

## 规则归属信息
- **项目作者**：Dell
- **规则更新时间**：2026-11-10
