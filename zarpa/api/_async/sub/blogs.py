from __future__ import annotations
from typing import Any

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
		Get a blog by ID (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return resp.Blog(await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}")).json())

	async def delete_blog(self, blogId: str) -> dict[str, Any]:
		"""
		Deleting blog (tested live).

		**Parameters**:
		- blogId: str
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}")).json()

	async def delete_wiki(self, wikiId: str) -> dict[str, Any]:
		"""
		Deleting wiki.

		Not tested live: the bot account has no wiki entries of its own.

		**Parameters**:
		- wikiId: str
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}")).json()

	async def post_blog(self, title: str, content: str, images: list[str] | None = None) -> dict[str, Any]:
		"""
		Publish a blog in the community (tested live).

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
		The posts of a user in the community, from newest to oldest, with their text (tested live).

		**Parameters**
		- userId : ID of the user.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog?type=user&q={userId}&start={start}&size={size}")).json()).get("blogList") or []
		return [resp.Blog(x) for x in result]

	async def edit_blog(self, blogId: str, title: str, content: str) -> dict[str, Any]:
		"""
		Change the title and text of a blog (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- title : New title.
		- content : New text.
		"""
		data = {"title": title, "content": content, "type": 0, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}", data)).json()

	async def get_recent_blogs(self, size: int = 25, pageToken: str | None = None) -> list[resp.Blog]:
		"""
		The latest posts of the community (blogs and quick posts), from newest to oldest (tested live).

		**Parameters**
		- size : Size of the list.
		- pageToken : To ask for older posts (see ``get_recent_blogs_page``).
		"""
		return (await self.get_recent_blogs_page(size, pageToken)).items

	async def get_recent_blogs_page(self, size: int = 25, pageToken: str | None = None) -> Page[resp.Blog]:
		"""
		A page of the latest posts, with the token of the next (older) page. To go through
		them: ``paginate(sub.get_recent_blogs_page, size=100, limit=500)`` (tested live).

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
		The featured posts of the community (the ones the staff highlights, like the rules) (tested live).

		**Parameters**
		- size : Size of the list.
		"""
		result = (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/featured?start=0&size={size}")).json())["featuredList"]
		return [resp.Blog(x["refObject"]) for x in result if x.get("refObject")]

	async def like_blog(self, blogId: str) -> dict[str, Any]:
		"""
		Like a post, like the heart in the app (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		"""
		data = {"value": 4, "eventSource": "UserProfileView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/vote?cv=1.2", data)).json()

	async def unlike_blog(self, blogId: str) -> dict[str, Any]:
		"""
		Remove the like from a post (tested live).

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

	async def get_blog_categories(self, size: int = 25) -> list[resp.BlogCategory]:
		"""
		The categories of posts of the community (tested live).

		**Parameters**
		- size : Size of the list.
		"""
		return [resp.BlogCategory(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog-category?size={size}")).json()).get("blogCategoryList") or []]

	async def get_wikis(self, start: int = 0, size: int = 25) -> list[resp.Wiki]:
		"""
		The wiki entries of the community catalog (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Wiki(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item?type=catalog-all&start={start}&size={size}")).json()).get("itemList") or []]

	async def get_user_wikis(self, userId: str, start: int = 0, size: int = 25) -> list[resp.Wiki]:
		"""
		The wiki entries of a user (tested live).

		**Parameters**
		- userId : ID of the User.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Wiki(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item?type=user-all&uid={userId}&start={start}&size={size}")).json()).get("itemList") or []]

	async def get_wiki_info(self, wikiId: str) -> resp.Wiki:
		"""
		A wiki entry by ID (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		return resp.Wiki((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item/{wikiId}")).json()).get("item") or {})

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

	async def delete_blog_comment(self, blogId: str, commentId: str) -> dict[str, Any]:
		"""
		Delete a comment of a post: your own, or any if the account is staff (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}")).json()

	async def like_comment(self, blogId: str, commentId: str) -> dict[str, Any]:
		"""
		Like a comment of a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		data = {"value": 1, "eventSource": "CommentDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}/vote?cv=1.2&value=1", data)).json()

	async def unlike_comment(self, blogId: str, commentId: str) -> dict[str, Any]:
		"""
		Remove the like of a comment of a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}/vote?eventSource=CommentDetailView")).json()

	async def comment_on_wiki(self, wikiId: str, message: str, replyTo: str | None = None) -> resp.Comment:
		"""
		Comment on a wiki entry, or answer a comment (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- message : The comment.
		- replyTo : ID of another comment, to answer it.
		"""
		data = {"content": message, "mediaList": [], "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		if replyTo: data["respondTo"] = replyTo
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/comment", data)).json()).get("comment") or {})

	async def delete_wiki_comment(self, wikiId: str, commentId: str) -> dict[str, Any]:
		"""
		Delete a comment of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}")).json()

	async def like_wiki(self, wikiId: str) -> dict[str, Any]:
		"""
		Like a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		data = {"value": 4, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/vote?cv=1.2", data)).json()

	async def unlike_wiki(self, wikiId: str) -> dict[str, Any]:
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

	async def vote_poll(self, blogId: str, optionId: str) -> dict[str, Any]:
		"""
		Vote in a poll (tested live).

		**Parameters**
		- blogId : ID of the poll.
		- optionId : The ``polloptId`` of the answer.
		"""
		data = {"value": 1, "eventSource": "PostDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/poll/option/{optionId}/vote", data)).json()

	async def tip_blog(self, blogId: str, coins: int) -> dict[str, Any]:
		"""
		Give coins to a post, like the props in the app; the coins leave the wallet of the
		account (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- coins : How many coins.
		"""
		data = {"coins": coins, "tippingContext": {"transactionId": str(uuid4())}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/tipping", data)).json()

	async def get_blog_tippers(self, blogId: str, start: int = 0, size: int = 25) -> list[resp.Tipper]:
		"""
		Who gave coins to a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Tipper(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/tipping/tipped-users-summary?start={start}&size={size}")).json()).get("tippedUserList") or []]

	async def tip_wiki(self, wikiId: str, coins: int) -> dict[str, Any]:
		"""
		Give coins to a wiki entry; the coins leave the wallet of the account.

		Not tested live: it spends coins.

		**Parameters**
		- wikiId : ID of the wiki entry.
		- coins : How many coins (1 to 500).
		"""
		data = {"objectId": wikiId, "objectType": 2, "coins": coins, "tippingContext": {"transactionId": str(uuid4())}, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/tipping", data)).json()

	async def get_wiki_tippers(self, wikiId: str, start: int = 0, size: int = 25) -> list[resp.Tipper]:
		"""
		Who gave coins to a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Tipper(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item/{wikiId}/tipping/tipped-users-summary?start={start}&size={size}")).json()).get("tippedUserList") or []]

	async def thank_blog_tipper(self, blogId: str, userId: str) -> dict[str, Any]:
		"""
		Thank someone who gave coins to a blog (author only; marks ``lastThankedTime``).

		Not tested live: dynamic route of the server, checked against its source.

		**Parameters**
		- blogId : ID of the Blog.
		- userId : ID of the user who tipped.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/tipping/tipped-users/{userId}/thank")).json()

	async def thank_wiki_tipper(self, wikiId: str, userId: str) -> dict[str, Any]:
		"""
		Thank someone who gave coins to a wiki entry (author only; marks ``lastThankedTime``).

		Not tested live: dynamic route of the server, checked against its source.

		**Parameters**
		- wikiId : ID of the wiki entry.
		- userId : ID of the user who tipped.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/tipping/tipped-users/{userId}/thank")).json()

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

	async def get_wiki_categories(self, start: int = 0, size: int = 25) -> list[resp.WikiCategory]:
		"""
		The categories of the wiki catalog of the community (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.WikiCategory(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item-category?start={start}&size={size}")).json()).get("itemCategoryList") or []]

	async def edit_blog_comment(self, blogId: str, commentId: str, message: str) -> resp.Comment:
		"""
		Change the text of a comment the account wrote on a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		- message : The new text.
		"""
		data = {"content": message, "mediaList": [], "timestamp": int(time() * 1000)}
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}", data)).json()).get("comment") or {})

	async def get_comment_likes(self, blogId: str, commentId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a comment of a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- commentId : ID of the comment.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/blog/{blogId}/comment/{commentId}/vote?start={start}&size={size}"
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("userProfileList") or []]

	async def get_wiki_comment_replies(self, wikiId: str, commentId: str, start: int = 0, size: int = 25) -> list[resp.Comment]:
		"""
		The replies to a comment of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}?start={start}&size={size}"
		return [resp.Comment(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("commentList") or []]

	async def edit_wiki_comment(self, wikiId: str, commentId: str, message: str) -> resp.Comment:
		"""
		Change the text of a comment the account wrote on a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		- message : The new text.
		"""
		data = {"content": message, "mediaList": [], "timestamp": int(time() * 1000)}
		return resp.Comment((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}", data)).json()).get("comment") or {})

	async def like_wiki_comment(self, wikiId: str, commentId: str) -> dict[str, Any]:
		"""
		Like a comment of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		"""
		data = {"value": 1, "eventSource": "CommentDetailView", "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}/vote", data)).json()

	async def unlike_wiki_comment(self, wikiId: str, commentId: str) -> dict[str, Any]:
		"""
		Remove the like of a comment of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}/vote")).json()

	async def get_wiki_comment_likes(self, wikiId: str, commentId: str, start: int = 0, size: int = 25) -> list[resp.UserProfile]:
		"""
		Who liked a comment of a wiki entry (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- commentId : ID of the comment.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/item/{wikiId}/comment/{commentId}/vote?start={start}&size={size}"
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("userProfileList") or []]

	async def add_poll_option(self, blogId: str, title: str) -> resp.Blog:
		"""
		Add an answer to a poll; the account votes it at the same time, keeping its other vote
		(tested live).

		**Parameters**
		- blogId : ID of the poll.
		- title : The new answer.
		"""
		data = {"title": title, "type": 0, "mediaList": [], "timestamp": int(time() * 1000)}
		return resp.Blog((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/poll/option", data)).json()).get("blog") or {})

	async def get_my_poll_votes(self, blogId: str) -> list[dict[str, Any]]:
		"""
		The answers of a poll the account voted, each with its ``polloptId`` and ``title``
		(tested live).

		**Parameters**
		- blogId : ID of the poll.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/poll/options-joined")).json()).get("polloptList") or []

	async def create_quiz(self, title: str, questions: list[dict[str, Any]], content: str = "") -> resp.Blog:
		"""
		Publish a quiz (tested live). The questions, with their ``quizQuestionId`` and the
		``optId`` of each answer, are in ``quizQuestionList`` of the data of the result.

		**Parameters**
		- title : Title of the quiz.
		- questions : One dict per question: ``title``, ``options`` (the answers), ``correct``
		  (index of the right answer, or a list of indexes) and, if you want, ``explanation``.
		- content : Text of the quiz.
		"""
		lista = []
		for question in questions:
			correct = question.get("correct", 0)
			right = set(correct if isinstance(correct, list) else [correct])
			lista.append({
				"title": question["title"],
				"mediaList": [],
				"extensions": {
					"quizAnswerExplanation": question.get("explanation", ""),
					"quizQuestionOptList": [{"title": option, "mediaList": [], "isCorrect": index in right} for index, option in enumerate(question["options"])],
				},
			})
		data = {"title": title, "content": content, "type": 6, "mediaList": [], "quizQuestionList": lista, "extensions": {}, "timestamp": int(time() * 1000)}
		return resp.Blog((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog", data)).json()).get("blog") or {})

	async def answer_quiz(self, blogId: str, answers: dict[str, str | list[str]], hell: bool = False) -> dict[str, Any]:
		"""
		Send the answers to a quiz and get the result: ``latestScore`` (0 to 100),
		``highestScore``, ``isFinished`` (all right) and ``beatRate`` (tested live).

		**Parameters**
		- blogId : ID of the quiz.
		- answers : ``quizQuestionId`` → ``optId`` of the chosen answer (or a list of them).
		- hell : True for the hard mode.
		"""
		lista = [{"quizQuestionId": question, "optIdList": option if isinstance(option, list) else [option]} for question, option in answers.items()]
		data = {"mode": 1 if hell else 0, "quizAnswerList": lista, "timestamp": int(time() * 1000)}
		return (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/quiz/result", data)).json()).get("quizResult") or {}

	async def get_quiz_ranking(self, blogId: str, start: int = 0, size: int = 25) -> list[dict[str, Any]]:
		"""
		The ranking of a quiz: each one with ``author`` and ``highestScore`` (tested live).

		**Parameters**
		- blogId : ID of the quiz.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/blog/{blogId}/quiz/result?start={start}&size={size}"
		return (await (await self.req.make_async_request("GET", url)).json()).get("quizResultRankingList") or []

	async def get_best_quizzes(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The quizzes the staff chose as the best (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/feed/quiz-best-quizzes?start={start}&size={size}"
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("blogList") or []]

	async def get_trending_quizzes(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The most played quizzes (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{self.comId}/s/feed/quiz-trending?start={start}&size={size}"
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("blogList") or []]

	async def add_bookmark(self, objectId: str, wiki: bool = False) -> dict[str, Any]:
		"""
		Save a post or a wiki entry in the bookmarks of the account (tested live).

		**Parameters**
		- objectId : ID of the Blog or the wiki entry.
		- wiki : True if it is a wiki entry.
		"""
		data = {"objectId": objectId, "objectType": 2 if wiki else 1, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/bookmark", data)).json()

	async def remove_bookmark(self, objectId: str) -> dict[str, Any]:
		"""
		Remove a post or a wiki entry from the bookmarks (tested live).

		**Parameters**
		- objectId : ID of the Blog or the wiki entry.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/bookmark/{objectId}")).json()

	async def get_bookmarks(self, start: int = 0, size: int = 20) -> list[resp.Bookmark]:
		"""
		The bookmarks of the account in the community: each one with ``refObjectId``,
		``refObjectType`` and the post in ``refObject`` (None if it was removed) (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Bookmark(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/bookmark?start={start}&size={size}")).json()).get("bookmarkList") or []]

	async def create_wiki(self, title: str, content: str, images: list[str] | None = None, props: dict[str, str] | None = None) -> resp.Wiki:
		"""
		Publish a wiki entry (tested live).

		**Parameters**
		- title : Title of the entry.
		- content : Text of the entry.
		- images : Links of images already uploaded (``upload_media``); the first is the icon.
		- props : The small table of the entry, name → value (for example {"Tipo": "Bloque"}).
		"""
		extensions: dict[str, Any] = {}
		if props:
			extensions["props"] = [{"title": name, "type": "text", "value": value} for name, value in props.items()]
		data = {"label": title, "content": content, "mediaList": [[100, link, None] for link in images or []], "extensions": extensions, "eventSource": "GlobalComposeMenu", "timestamp": int(time() * 1000)}
		return resp.Wiki((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item", data)).json()).get("item") or {})

	async def edit_wiki(self, wikiId: str, title: str | None = None, content: str | None = None) -> dict[str, Any]:
		"""
		Change the title or the text of a wiki entry of the account (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- title : New title.
		- content : New text.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if title is not None: data["label"] = title
		if content is not None: data["content"] = content
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}", data)).json()

	async def get_wiki_contributors(self, wikiId: str) -> list[resp.UserProfile]:
		"""
		Who made a wiki entry: the author first (``contributorType`` 1 in its data), then the
		people credited (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		return [resp.UserProfile(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item/{wikiId}/contributors")).json()).get("contributorList") or []]

	async def set_wiki_contributors(self, wikiId: str, userIds: list[str]) -> dict[str, Any]:
		"""
		Choose who is credited in a wiki entry, in order; the author (or the staff) can do it
		(tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		- userIds : IDs of the members credited.
		"""
		data = {"contributorUidList": userIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/contributors", data)).json()

	async def save_wiki(self, wikiId: str) -> dict[str, Any]:
		"""
		Save a wiki entry of the catalog in the wikis of the account's profile (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		data = {"destinationUid": self.userId, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/tag", data)).json()

	async def unsave_wiki(self, wikiId: str) -> dict[str, Any]:
		"""
		Remove a saved wiki entry from the wikis of the account's profile (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		data = {"itemIdList": [wikiId], "sourceUid": self.userId, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/batch-delete", data)).json()

	async def remove_from_catalog(self, wikiIds: list[str]) -> dict[str, Any]:
		"""
		Take wiki entries out of the catalog; only the staff (tested live). The approved copies
		are archived and the original entries of their authors stay.

		**Parameters**
		- wikiIds : IDs of the entries of the catalog (up to 100).
		"""
		data = {"itemIdList": wikiIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiIds[0]}/batch-delete", data)).json()

	async def fork_wiki(self, wikiId: str) -> resp.Wiki:
		"""
		Make a copy of a wiki entry of the catalog, owned by the account (tested live).

		**Parameters**
		- wikiId : ID of the wiki entry.
		"""
		return resp.Wiki((await (await self.req.make_async_request("POST", f"/x{self.comId}/s/item/{wikiId}/fork", {"timestamp": int(time() * 1000)})).json()).get("item") or {})

	async def get_catalog_category(self, categoryId: str, start: int = 0, size: int = 25) -> resp.CatalogCategory:
		"""
		A category of the catalog: ``category`` (``itemCategory``), ``subcategories``
		(``itemCategoryList``) and ``wikis`` (``itemList``) (tested live).

		**Parameters**
		- categoryId : ID of the category (``get_wiki_categories``).
		- start : Where to start the list of entries.
		- size : Size of the list of entries.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item-category/{categoryId}?start={start}&size={size}")).json()
		return resp.CatalogCategory({key: data.get(key) for key in ("itemCategory", "itemCategoryList", "itemList")})

	async def get_catalog_wikis(self, categoryId: str, start: int = 0, size: int = 25) -> list[resp.Wiki]:
		"""
		The entries of a category of the catalog (tested live).

		**Parameters**
		- categoryId : ID of the category; with the ID of a user, the wikis saved in their profile.
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Wiki(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item-category/{categoryId}/list?start={start}&size={size}")).json()).get("itemList") or []]

	async def get_catalog_previews(self, categoryIds: list[str]) -> dict[str, list[dict[str, Any]]]:
		"""
		The first entries of several categories at once, by category ID (tested live).

		**Parameters**
		- categoryIds : IDs of the categories.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/item-category/{','.join(categoryIds)}/item-previews")).json()).get("itemPreviews") or {}

	async def get_blog_reactions(self, blogId: str) -> list[resp.Reaction]:
		"""
		The reactions of a post: each one with ``key``, ``kind``, ``value``, ``count`` and
		``selected`` (tested live). The AltAmino app does not show them yet.

		**Parameters**
		- blogId : ID of the Blog.
		"""
		return [resp.Reaction(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/reaction")).json()).get("reactionList") or []]

	async def add_blog_reaction(self, blogId: str, value: str, kind: str = "emoji", replace: bool = False) -> list[resp.Reaction]:
		"""
		React to a post with an emoji or a sticker; returns the reactions of the post
		(tested live). Up to 3 different reactions per person, and 20 per minute.

		**Parameters**
		- blogId : ID of the Blog.
		- value : The emoji, or the ``stickerId``.
		- kind : "emoji" or "sticker".
		- replace : True to remove the account's other reactions to that post.
		"""
		data = {"kind": kind, "value": value}
		return [resp.Reaction(x) for x in (await (await self.req.make_async_request("PUT" if replace else "POST", f"/x{self.comId}/s/blog/{blogId}/reaction", data)).json()).get("reactionList") or []]

	async def remove_blog_reaction(self, blogId: str, value: str, kind: str = "emoji") -> list[resp.Reaction]:
		"""
		Remove a reaction the account put on a post (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- value : The emoji, or the ``stickerId``.
		- kind : "emoji" or "sticker".
		"""
		key = quote(f"{kind}:{value}", safe="")
		return [resp.Reaction(x) for x in (await (await self.req.make_async_request("DELETE", f"/x{self.comId}/s/blog/{blogId}/reaction/{key}")).json()).get("reactionList") or []]

	async def set_blog_categories(self, blogId: str, categoryIds: list[str]) -> list[str]:
		"""
		Choose the categories of a post (up to 10); the author or the staff can do it. Returns
		the ones that were kept (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- categoryIds : IDs of the categories (``get_blog_categories``); an empty list removes them.
		"""
		data = {"taggedBlogCategoryIdList": categoryIds, "timestamp": int(time() * 1000)}
		return (await (await self.req.make_async_request("POST", f"/x{self.comId}/s/blog/{blogId}/blog-category", data)).json()).get("taggedBlogCategoryIdList") or []


	async def get_next_quiz(self, blogId: str) -> resp.Blog:
		"""
		Another quiz of the community to play after this one.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- blogId : ID of the quiz just played.
		"""
		return resp.Blog((await (await self.req.make_async_request("GET", f"/x{self.comId}/s/blog/{blogId}/quiz/next")).json()).get("blog") or {})

	async def get_blog_feed(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The latest posts of the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/blog?start={start}&size={size}")).json()).get("blogList") or []]

	async def get_following_blogs(self, start: int = 0, size: int = 25) -> list[resp.Blog]:
		"""
		The latest posts of the members the account follows in the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		return [resp.Blog(x) for x in (await (await self.req.make_async_request("GET", f"/x{self.comId}/s/feed/blog-following?start={start}&size={size}")).json()).get("blogList") or []]

	async def vote_story_poll(self, sceneId: str, optionId: str) -> dict[str, Any]:
		"""
		Vote in the poll of a scene of a story.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- sceneId : ID of the scene.
		- optionId : ID of the option.
		"""
		return await (await self.req.make_async_request("POST", f"/x{self.comId}/s/scene/{sceneId}/poll/option/{optionId}/vote")).json()
