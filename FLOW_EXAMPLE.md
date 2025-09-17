# Complete Conversation Flow Example

## 🔄 **Step-by-Step Flow:**

### **Step 1: User chats 4 times (no saving)**
```javascript
// Chat 1
const response1 = await chatWithAI("What is Python?");
// Chat 2  
const response2 = await chatWithAI("How do I install it?");
// Chat 3
const response3 = await chatWithAI("What are the benefits?");
// Chat 4
const response4 = await chatWithAI("Show me a simple example");
```

### **Step 2: Frontend creates conversation with all 4 chats**
```javascript
const conversationResponse = await generateConversationTitle([
  {role: "user", content: "What is Python?"},
  {role: "assistant", content: response1.response},
  {role: "user", content: "How do I install it?"},
  {role: "assistant", content: response2.response},
  {role: "user", content: "What are the benefits?"},
  {role: "assistant", content: response3.response},
  {role: "user", content: "Show me a simple example"},
  {role: "assistant", content: response4.response}
]);

// Response: {title: "Python Programming Basics", conversation_id: "abc-123"}
const conversationId = conversationResponse.conversation_id;
```

### **Step 3: Future messages include conversation_id**
```javascript
// Chat 5 (with conversation_id - will be saved)
const response5 = await chatWithAI("Can you explain variables?", {
  conversation_id: conversationId  // This saves both user and AI messages to conversation
});

// Chat 6 (with conversation_id - will be saved)
const response6 = await chatWithAI("What about functions?", {
  conversation_id: conversationId  // This saves both user and AI messages to conversation
});
```

### **Step 4: Get all conversations**
```javascript
const conversations = await getUserConversations();
// Returns: [{id: "abc-123", title: "Python Programming Basics", message_count: 6}]
```

## 📡 **API Endpoints:**

### **1. AI Chat (with optional conversation_id)**
```
POST /ai/chat
{
  "user_input": "What is Python?",
  "user_context": {
    "conversation_id": "abc-123"  // Optional - if present, saves messages
  },
  "stream": false
}
```

### **2. Create Conversation**
```
POST /conversation-title/generate
{
  "messages": [
    {"role": "user", "content": "What is Python?"},
    {"role": "assistant", "content": "Python is a programming language..."}
  ]
}
```

### **3. Get All Conversations**
```
GET /conversations
```

### **4. Get Conversation Messages**
```
GET /conversations/{conversation_id}/messages
```

## 🔑 **Key Points:**

- ✅ **Initial chats**: No saving, just AI responses
- ✅ **After 4 chats**: Create conversation with title and save all messages
- ✅ **Future chats**: Include conversation_id in user_context to save messages
- ✅ **Conversation management**: Get all conversations, get messages, etc.
- ✅ **Automatic saving**: When conversation_id is present, both user and AI messages are saved

