from __future__ import annotations

from time import time
from urllib.parse import quote
from uuid import uuid4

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

	async def get_blog_comments(self, blogId: str, sorting: str = "newest", start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		The comments of a post, without the replies (tested live). Each one says how many
		replies it has in ``subcommentsCount``; they are in ``get_comment_replies``.

		**Parameters**
		- blogId : ID of the Blog.
		- sorting : "newest", "oldest" or "vote".
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/blog/{blogId}/comment?sort={sorting}&start={start}&size={size}"
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("commentList") or []]

	async def get_comment_replies(self, blogId: str, commentId: str) -> list[resp.Comment]:
		"""
		The replies to a comment of a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}")).json()).get("commentList") or []]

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

	async def comment_on_blog(self, blogId: str, message: str, replyTo: str | None = None) -> resp.Comment:
		"""
		Comment on a post, or answer a comment with ``replyTo`` (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- message : The comment (Amino formatting like [C] or [B] works).
		- replyTo : ID of a comment of the post, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/comment", data)).json()).get("comment") or {})

	async def delete_blog_comment(self, blogId: str, commentId: str) -> dict:
		"""
		Delete a comment of a post: your own, or any if the account is staff (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}")).json()

	async def like_comment(self, blogId: str, commentId: str) -> dict:
		"""
		Like a comment of a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		data = {"value": 1, "eventSource": "CommentDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}/vote?cv=1.2&value=1", data)).json()

	async def unlike_comment(self, blogId: str, commentId: str) -> dict:
		"""
		Remove the like of a comment of a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}/vote?eventSource=CommentDetailView")).json()

	async def comment_on_wiki(self, wikiId: str, message: str) -> resp.Comment:
		"""
		Comment on a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- message : The comment.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/comment", data)).json()).get("comment") or {})

	async def delete_wiki_comment(self, wikiId: str, commentId: str) -> dict:
		"""
		Delete a comment of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}")).json()

	async def like_wiki(self, wikiId: str) -> dict:
		"""
		Like a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		data = {"value": 4, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/vote?cv=1.2", data)).json()

	async def unlike_wiki(self, wikiId: str) -> dict:
		"""
		Remove the like of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}/vote?eventSource=PostDetailView")).json()

	async def create_poll(self, title: str, options: list[str], content: str = "") -> resp.Blog:
		"""
		Publish a poll; the options are in ``polloptList`` of the result, each with its
		``polloptId`` (tested live).

		**Parameters**
		- title : The question.
		- options : The answers.
		- content : Text under the question.
		"""
		data = {"title": title, "content": content, "type": 4, "mediaList": [], "eventSource": "GlobalComposeMenu",
			"polloptList": [{"title": option, "type": 0, "mediaList": None} for option in options],
			"extensions": {"pollDuration": 86400}, "latitude": 0, "longitude": 0, "address": None, "timestamp": int(time() * 1000)}
		return resp.Blog((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog", data)).json()).get("blog") or {})

	async def vote_poll(self, blogId: str, optionId: str) -> dict:
		"""
		Vote in a poll (tested live).

		**Parameters**
		- blogId : ID of the poll.
		- optionId : The ``polloptId`` of the answer.
		"""
		data = {"value": 1, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/poll/option/{optionId}/vote", data)).json()

	async def tip_blog(self, blogId: str, coins: int) -> dict:
		"""
		Give coins to a post, like the props in the app; the coins leave the wallet of the
		account (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- coins : How many coins.
		"""
		data = {"coins": coins, "tippingContext": {"transactionId": str(uuid4())}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/tipping", data)).json()

	async def get_blog_tippers(self, blogId: str, start: int = 0, size: int = 25) -> list[dict]:
		"""
		Who gave coins to a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/tipping/tipped-users-summary?start={start}&size={size}")).json()).get("tippedUserList") or []

	async def search_blogs(self, query: str, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		Search posts of the community by text (tested live).

		**Parameters**
		- query : What to look for.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/blog?type=search&q={quote(query, safe='')}&start={start}&size={size}"
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("blogList") or []]

	async def get_hidden_blogs(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The posts the staff has hidden (tested live). Only for the staff.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/blog-disabled?start={start}&size={size}")).json()).get("blogList") or []]

	async def get_category_blogs(self, categoryId: str, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The posts of a category (tested live). The categories are in ``get_blog_categories``.

		**Parameters**
		- categoryId : ID of the category.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/blog-category/{categoryId}/blog-list?start={start}&size={size}"
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("blogList") or []]

	async def get_blog_likes(self, blogId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/vote?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_wiki_likes(self, wikiId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item/{wikiId}/vote?start={start}&size={size}")).json()).get("userProfileList") or []]

	async def get_more_featured_blogs(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The posts of the featured categories, besides ``get_featured_blogs`` (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/featured-more?start={start}&size={size}")).json()).get("blogList") or []]

	async def get_wiki_categories(self, start: int = 0, size: int = 25) -> list[dict]:
		"""
		The categories of the wiki catalog of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item-category?start={start}&size={size}")).json()).get("itemCategoryList") or []
