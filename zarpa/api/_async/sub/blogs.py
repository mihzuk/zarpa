from __future__ import annotations

from time import time
from urllib.parse import quote

from zarpa.api.base import AsyncBaseClass
from zarpa.objects import resp
from zarpa.utils.pagination import Page


class CommunityBlogsModule(AsyncBaseClass):
	comId: str | int | None

	async def get_blog_info(self, blogId: str) -> resp.Blog:
		"""
		Get a blog by ID.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return resp.Blog(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}")).json())

	async def delete_blog(self, blogId: str):
		"""
		Deleting blog.

		**Parameters**:
		- blogId: str
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}")).json()

	async def delete_wiki(self, wikiId: str):
		"""
		Deleting wiki.

		**Parameters**:
		- wikiId: str
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}")).json()

	async def post_blog(self, title: str, content: str, images: list[str] | None = None) -> dict:
		"""
		Publish a blog in the community.

		**Parameters**
		- title : Title of the blog.
		- content : Text of the blog. Supports the Amino format codes ([C], [B]...) and text links like [Rules|ndc://x1/blog/id].
		- images : Links of images already uploaded (``upload_media``), in order. As in the app, they go
		  on top of the blog and the first one is the cover shown in the feed.
		"""
		data = {"title": title, "content": content, "type": 0, "timestamp": int(time() * 1000)}
		if images:
			data["mediaList"] = [[100, link, None] for link in images]
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog", data)).json()

	async def get_user_blogs(self, userId: str, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The posts of a user in the community, from newest to oldest, with their text.

		**Parameters**
		- userId : ID of the user.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog?type=user&q={userId}&start={start}&size={size}")).json()).get("blogList") or []
		return [resp.Blog(x) for x in result]

	async def edit_blog(self, blogId: str, title: str, content: str) -> dict:
		"""
		Change the title and text of a blog.

		**Parameters**
		- blogId : ID of the Blog.
		- title : New title.
		- content : New text.
		"""
		data = {"title": title, "content": content, "type": 0, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}", data)).json()

	async def get_recent_blogs(self, size: int = 25, pageToken: str | None = None) -> list[resp.Blog]:
		"""
		The latest posts of the community (blogs and quick posts), from newest to oldest.

		**Parameters**
		- size : Size of the list.
		- pageToken : To ask for older posts (see ``get_recent_blogs_page``).
		"""
		return (await self.get_recent_blogs_page(size, pageToken)).items

	async def get_recent_blogs_page(self, size: int = 25, pageToken: str | None = None) -> Page[resp.Blog]:
		"""
		A page of the latest posts, with the token of the next (older) page. To go through
		them: ``paginate(sub.get_recent_blogs_page, size=100, limit=500)``.

		**Parameters**
		- size : Size of the page.
		- pageToken : The ``next_page_token`` of the previous page (None: the newest).
		"""
		url = f"/x{self.comId}/s/feed/blog-all?pagingType=t&size={size}"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return Page([resp.Blog(x) for x in data.get("blogList") or []], (data.get("paging") or {}).get("nextPageToken"))

	async def get_featured_blogs(self, size: int = 25) -> list[resp.Blog]:
		"""
		The featured posts of the community (the ones the staff highlights, like the rules).

		**Parameters**
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/featured?start=0&size={size}")).json())["featuredList"]
		return [resp.Blog(x["refObject"]) for x in result if x.get("refObject")]

	async def like_blog(self, blogId: str) -> dict:
		"""
		Like a post, like the heart in the app.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		data = {"value": 4, "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/vote?cv=1.2", data)).json()

	async def unlike_blog(self, blogId: str) -> dict:
		"""
		Remove the like from a post.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/vote?eventSource=UserProfileView")).json()

	async def get_blog_comments(self, blogId: str, sorting: str = "newest", start: int = 0, size: int = 25, parentId: str | None = None) -> list[resp.Comment]:
		"""
		The comments of a post (tested live). With ``parentId``, the replies to that comment.

		**Parameters**
		- blogId : ID of the Blog.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		- parentId : ID of a comment, to get its replies.
		"""
		url = f"/x{self.comId}/s/blog/{blogId}/comment?sort={sorting}&start={start}&size={size}"
		if parentId: url += f"&parentId={parentId}"
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("commentList") or []]

	async def get_stories(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The stories of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/story?start={start}&size={size}")).json()).get("blogList") or []]

	async def get_blog_categories(self, size: int = 25) -> list[dict]:
		"""
		The categories of posts of the community (tested live).

		**Parameters**
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog-category?size={size}")).json()).get("blogCategoryList") or []

	async def get_wikis(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The wiki entries of the community catalog (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item?type=catalog-all&start={start}&size={size}")).json()).get("itemList") or []

	async def get_user_wikis(self, userId: str, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The wiki entries of a user (tested live).

		**Parameters**
		- userId : ID of the User.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item?type=user-all&uid={userId}&start={start}&size={size}")).json()).get("itemList") or []

	async def get_wiki_info(self, wikiId: str) -> dict:
		"""
		A wiki entry by ID (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item/{wikiId}")).json()).get("item") or {}

	async def get_wiki_comments(self, wikiId: str, sorting: str = "newest", start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		The comments of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item/{wikiId}/comment?sort={sorting}&start={start}&size={size}")).json()).get("commentList") or []]
