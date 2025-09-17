# Frontend API Documentation

This document provides the essential conversation management APIs your frontend needs.

## Base URL

```
http://localhost:8000
```

## Authentication

All endpoints require JWT authentication. Include the token in the Authorization header:

```javascript
const headers = {
  Authorization: `Bearer ${jwt_token}`,
  "Content-Type": "application/json",
};
```

---

## Conversation Management APIs

### PUT `/conversations/{conversation_id}/title`

Update the title of a conversation.

#### Request

- **URL Parameter**: `new_title` (query parameter)

#### Example

```javascript
const response = await fetch(
  `/conversations/${conversationId}/title?new_title=${encodeURIComponent(
    "New Title"
  )}`,
  {
    method: "PUT",
    headers: {
      Authorization: `Bearer ${token}`,
    },
  }
);

const updatedConversation = await response.json();
```

### DELETE `/conversations/{conversation_id}`

Delete a conversation (soft delete).

#### Response

```typescript
interface DeleteResponse {
  message: string;
  success: boolean;
}
```

#### Example

```javascript
const response = await fetch(`/conversations/${conversationId}`, {
  method: "DELETE",
  headers: {
    Authorization: `Bearer ${token}`,
  },
});

const result = await response.json();
// result = { "message": "Conversation deleted successfully", "success": true }
```

---

## Frontend Integration Example

```javascript
// Update conversation title
const updateTitle = async (conversationId, newTitle) => {
  const response = await fetch(
    `/conversations/${conversationId}/title?new_title=${encodeURIComponent(
      newTitle
    )}`,
    {
      method: "PUT",
      headers: { Authorization: `Bearer ${token}` },
    }
  );

  return await response.json();
};

// Delete conversation
const deleteConversation = async (conversationId) => {
  const response = await fetch(`/conversations/${conversationId}`, {
    method: "DELETE",
    headers: { Authorization: `Bearer ${token}` },
  });

  return await response.json();
};
```

---

## Error Handling

All endpoints return appropriate HTTP status codes:

- `200` - Success
- `401` - Unauthorized (invalid/missing token)
- `404` - Not found
- `500` - Internal server error

Error responses include a `detail` field with the error message:

```json
{
  "detail": "Error message here"
}
```

---

## Notes

- **Authentication**: All endpoints require valid JWT token
- **User Isolation**: Users can only access their own conversations
- **Soft Delete**: Conversations are marked as inactive, not permanently deleted
