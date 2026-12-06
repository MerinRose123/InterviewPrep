# Behavioural Interview Questions

## 1. Tell me about a feature or project you built from scratch. How did you design the architecture, what tradeoffs did you make, and how did you handle edge cases?

**Starting point.** “On EventOps, I worked on scheduling that took participant availability into account. The feature needed to account for availability when users scheduled an event.”

Build out the answer with the part you owned, the data and request flow, where the availability check ran, and what happened when a booking was saved. Explain one design decision you actually made and the alternative you considered. For example, checking availability at submission improves freshness but adds work to the request. If requests can overlap, explain how you handled a slot becoming unavailable between the check and the save. Prepare to discuss missing availability and time-zone boundaries if they applied. Close with how you tested the behaviour and what you observed after rollout.

[EventOps contributions](../Projects/EventOps/01_Project_Overview.md#my-contributions) · [EventOps engineering challenges](../Projects/EventOps/03_Engineering_Challenges.md)

## 2. Tell me about a disagreement you had with a manager or teammate. How did you handle it, and what was the outcome?

**Answer structure.** “We disagreed about [specific decision]. I favoured [your approach] because [reason], while my manager or teammate was concerned about [their reason]. I asked what constraint mattered most, and we compared the options against [shared goal or evidence]. We decided to [decision]. I supported the decision by [your action], and the result was [observed outcome].”

Choose a real disagreement, even if the team ultimately chose the other approach. Explain what you did to move the decision forward and how you worked with the person afterwards.

## 3. Tell me about a production issue you encountered. How did you handle it?

**Answer structure.** Start with the production symptom and who was affected. Explain what you did first to contain the impact, how you communicated progress, and which evidence identified the cause. Describe your role in the fix, how you verified recovery, and what you changed to prevent recurrence.

**Related release example.** “During the Cloud Manager 16 release, installation failed even though the OCI CLI version was pinned. A newer release of a related dependency caused the failure. We resolved it by prepackaging the CLI with its dependencies so deployment used a controlled dependency set.” This is a documented release failure. If the interviewer asks specifically for a live production incident, prepare an example with confirmed production impact.

[Cloud Manager debugging stories](../Projects/PeopleSoft/Debugging_Stories.md)

## 4. When you encounter a bug, how do you troubleshoot it?

**Sample answer.** “I first clarify the expected behaviour and establish the scope. I capture a failing input, the environment, and a request or job ID, then compare a failing case with a successful one. I follow the request through logs, traces, and relevant data, and check recent code, configuration, and data changes. I test one hypothesis at a time. If I can’t reproduce it locally, I look for a difference in the data, environment, or timing and add targeted instrumentation if needed.

“For a live issue, I contain the impact while investigating. Once I isolate the cause, I reproduce it in a regression test where feasible, make the smallest fix that addresses it, and verify the original failure and nearby edge cases. After deployment, I check that errors stay down and the affected workflow behaves correctly.”

## 5. Tell me about a time you mentored a teammate or led a feature. How did you help others succeed, and what was the outcome?

**Feature leadership starting point.** “On EventOps, I improved the pytest setup and expanded coverage in important areas from about 40% to 70%. I used mocking to test behaviour that depended on external collaborators.” If you led this work, explain how you chose the first areas to cover, coordinated contributions, and helped teammates use the setup. Close with the coverage gain and any team outcome you can verify.

**Mentoring answer structure.** Describe what your teammate wanted to learn, how you adapted your support, and when you handed the work back. Close with something they could do independently afterwards.

[EventOps contributions](../Projects/EventOps/01_Project_Overview.md#my-contributions)

## Role, ownership, and career-fit questions

These are useful behavioural and recruiter-screening prompts. Keep answers conversational, distinguish your individual work from team outcomes, and use the detailed project guides when an interviewer asks for technical depth.

### 6. Can you give me a high-level overview of your current role and last couple of roles?

“I’m a Senior Software Engineer at Oracle, working on PeopleSoft Cloud Manager, a platform for provisioning and managing PeopleSoft environments on OCI. My work has focused on backend engineering, cloud infrastructure, automation, reliability, and lifecycle workflows such as provisioning, cloning, bootstrap, and upgrades. I work across Python, Java, SQL, OCI services, databases, Terraform, Docker, and CI/CD.

“Before Oracle, I was a Full Stack Developer at InApp, where I built applications with Python, Django, Flask, PostgreSQL, Celery, Angular, and JavaScript. That gave me a strong foundation in APIs and end-to-end application development. Across 7+ years in software engineering, I’ve increasingly focused on backend, platform, cloud, and distributed-systems work.”

**Follow-up:** Be ready to name one concrete feature and your own contribution at each role. For Cloud Manager, see [PeopleSoft project overview](../Projects/PeopleSoft/01_Project_Overview.md).

### 7. What was your most complex project? What is your experience improving performance or scalability?

“One of the most complex systems I’ve worked on is PeopleSoft Cloud Manager. It is a mature platform with multiple application, database, and cloud-infrastructure components. A change to a provisioning or upgrade workflow can cross service boundaries and leave resources in partially completed states, so I had to understand dependencies, failure scenarios, and recovery as well as implement the feature.

“My work included provisioning, cloning, bootstrap, upgrades, infrastructure automation, and database-backed workflows. For performance and scalability, I look beyond adding compute: I consider database work, resource utilization, automation bottlenecks, and how reliably workflows recover. Resource and cleanup improvements contributed to a reported 25% reduction in cloud costs. I also improved CI/CD workflows and reduced manual steps.”

When asked for proof, explain the cost comparison and the specific changes behind it. Don’t present customer count as throughput or claim a latency improvement without a measurement. See [PeopleSoft engineering challenges](../Projects/PeopleSoft/03_Engineering_Challenges.md) and [scaling and failure scenarios](../Projects/PeopleSoft/04_Scaling_and_Failure_Scenarios.md).

### 8. What is your current team structure, and how does the team collaborate?

“My current team has about ten people, including engineers, an architect, and a manager. We discuss technical approaches through design reviews and day-to-day conversations, and use code reviews and Jira to track work. Since Cloud Manager depends on other platform, infrastructure, and database components, some features also need coordination with partner teams. I’m comfortable owning work independently while keeping those teams involved when an interface or dependency affects the solution.”

Give a real example of a cross-team dependency if asked; avoid implying that every feature required the same teams or process.

### 9. How is work distributed, and how much ownership do you have?

“Work is prioritized around customer feedback, product requirements, and organizational priorities. For a feature, I’m generally expected to analyze the requirements and edge cases, help produce the functional design, then work through the technical design and implementation. Depending on the feature, that can involve Java, Python, shell scripting, Terraform, or Puppet.

“I’ve owned work end to end. One example is password manager functionality: I took it from functional analysis and design through technical design and backend implementation, then followed customer feedback with fixes and improvements. I’ve also owned parts of environment cloning, bootstrap, and upgrade workflows.”

### 10. How is success measured? How do you separate your contribution from the team’s?

“We look at customer impact, quality, reliability, delivery, performance, and operational efficiency. Examples of outcomes associated with my work include the reported 25% cloud-cost reduction, faster CI/CD workflows, reduced manual effort, and centralized credential management. I treat product delivery as a team result rather than assigning myself a percentage of the whole release. For features I own, I’m accountable for my analysis, design, implementation, debugging, and follow-up; cross-team dependencies and the final product outcome are shared.”

Use the same metric definition and time period as the underlying measurement. If asked to quantify build speed or manual effort, provide the measured baseline only if you can substantiate it.

### 11. Give an example of a change you drove.

“I noticed recurring manual work in engineering workflows such as provisioning, upgrades, validation, and troubleshooting. I worked on automating parts of those workflows and integrating the improvements into how the team worked, rather than leaving them as one-off scripts. I also contributed to engineering tools for log analysis and troubleshooting. The reported result was about a 30% productivity improvement in the relevant workflows.

“Another example was centralized credential management with OCI Vault and automated rotation. That reduced manual credential handling and made the process easier to maintain. In both cases, I helped identify the recurring problem, align on an approach, implement the change, and follow up on its impact.”

Be precise about which workflow the 30% refers to, how it was measured, and which parts you personally implemented. For the Vault story, see [credential rotation and recovery](../Projects/PeopleSoft/Cloud_Manager.md#how-oci-vault-protects-credentials).

### 12. Which cloud services do you know, and which have you used hands on?

“My strongest hands-on cloud experience is with OCI. I’ve worked with Compute, Storage, databases, Vault, Auto Scaling, networking, and Exadata in the context of provisioning and managing PeopleSoft environments. I’ve also worked with Terraform for infrastructure as code. I have experience with AWS, including EC2 and S3, though OCI is where I have the deeper platform experience.”

Separate services you configured or operated from services you have only studied, and connect each to a real workflow when possible.

### 13. What would your ideal next role look like?

“I’m looking for a Senior Software Engineer or Senior Backend/Platform Engineer role where I can solve meaningful problems in scalable systems. I’m especially interested in distributed systems, backend architecture, cloud platforms, performance, reliability, APIs, databases, and developer productivity. I value technical ownership across the lifecycle: understanding the problem, shaping the design, implementing it, operating it, and measuring whether it helped.”

### 14. What technologies are you most comfortable with?

“My strongest areas are Python, Java, backend development, SQL and databases, cloud and platform engineering, and infrastructure automation. I’ve worked with Django, Flask, REST APIs, Celery, PostgreSQL, Oracle Database, MongoDB, Redis, OpenSearch, OCI, AWS, Docker, Terraform, Jenkins, and CI/CD. Python and Java are my strongest programming languages. I’m comfortable learning or working across a broader stack when the problem calls for it.”

Tailor the list to the role, and distinguish deep hands-on experience from familiarity. See the [project interview guides](../Projects/README.md) for examples to support the claims.
