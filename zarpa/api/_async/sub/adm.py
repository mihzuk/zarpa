from __future__ import annotations
from typing import Any
from time import time
from zarpa.api.base import AsyncBaseClass
from zarpa.objects import args, resp
from zarpa import exceptions
from zarpa.utils.generators import Generator
from zarpa.utils.pagination import Page

from urllib.parse import quote

#la raíz del catálogo: sus categorías de arriba
CATALOG_ROOT = "00000000-0000-0000-0000-000000000001"


class CommunityAdminModule(AsyncBaseClass):
	comId: str | int | None



	async def ban_user(self, userId: str) -> dict[str, Any]:
		"""
		Ban a member from the community (curators and leaders).

		Not tested live: it acts on another member.
		"""
		return await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/user-profile/{userId}/ban", {"timestamp": Generator.reqtime()})).json()


	async def unban_user(self, userId: str) -> dict[str, Any]:
		"""
		Lift the ban of a member (curators and leaders).

		Not tested live: it acts on another member.
		"""
		return await (await self.req.make_async_request("POST",  f"/x{self.comId}/s/user-profile/{userId}/unban", {"timestamp": Generator.reqtime()})).json()
	

	async def create_wiki_category(self, title: str, parentCategoryId: str, content: str | None = None, media: list[Any] | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Create wiki category.

		Not tested live: it changes the catalog every member sees.

		**Parameters**
		- title: category title
		- parentCategoryId: parent category id
		- content: text
		- media: media list
			- idk, looks like a trash. i will remake it.
		"""
		data = {
			"icon": None,
			"content": content,
			"label": title,
			"mediaList": media,
			"parentCategoryId": parentCategoryId,
		}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/item-category", data)).json()
		
	async def create_shared_folder(self,title: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Create shared folder.

		Not tested live: it changes the shared folder every member sees.

		**Parameters**
		- title: folder title
		"""
		data = { "title": title }
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/shared-folder/folders", data)).json()

	async def submit_to_wiki(self, wikiId: str, message: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Submit wiki to curator review (tested live).

		**Parameters**
		- wikiId: wiki id
		- message: text 
		"""
		
		data = {
			"message": message,
			"itemId": wikiId
		}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/knowledge-base-request", data)).json()

	async def accept_wiki_request(self, requestId: str, destinationCategoryIdList: list[Any], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Accept wiki.

		Not tested live: it changes the catalog every member sees.

		**Parameters**
		- requestId: request Id
		- destinationCategoryIdList: Category id List
		"""
		data = {
			"destinationCategoryIdList": destinationCategoryIdList,
			"actionType": "create"
		}

		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/knowledge-base-request/{requestId}/approve", data)).json()

	async def reject_wiki_request(self, requestId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Reject wiki.

		Not tested live: it answers the request of another member.

		**Parameters**
		- requestId: request Id
		"""
		data: dict[str, Any] = {}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/knowledge-base-request/{requestId}/reject", data)).json()

	async def get_wiki_submissions(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict[str, Any]]:
		"""
		Get wiki submissions to be approved (tested live).

		**Parameters**
		- start: int = 0
			- start pos
		- size: int = 25
			- how much you want to get
		"""
		datos: list[dict[str, Any]] = (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/knowledge-base-request?type=all&start={start}&size={size}")).json())["knowledgeBaseRequestList"]
		return datos



	async def moderation_history(self, userId: str | None = None, blogId: str | None = None, wikiId: str | None = None, quizId: str | None = None, fileId: str | None = None, size: int = 25, comId: str | int | None = None) -> list[dict[str, Any]]:
		"""
		Getting moderation history of object (tested live).

		**Parameters**
		- userId: user Id
		- blogId: blog Id
		- wikiId: wiki Id
		- quizId: quiz Id
		- fileId: file Id
			- can be only one field
			- if all fields are None, getting all latest operations in "shared" moderation history
		- size: int = 25
			- how much you want to get
		"""
		object_types = {
			'userId': {'id': userId, 'type': 0},
			'blogId': {'id': blogId, 'type': 1},
			'wikiId': {'id': wikiId, 'type': 2},
			'quizId': {'id': quizId, 'type': 1},
			'fileId': {'id': fileId, 'type': 109}
		}

		for key, value in object_types.items():
			if value['id']:
				url = f"/x{comId or self.comId}/s/admin/operation?objectId={value['id']}&objectType={value['type']}&pagingType=t&size={size}"
				break
		else:
			url = f"/x{comId or self.comId}/s/admin/operation?pagingType=t&size={size}"
		datos: list[dict[str, Any]] = (await (await self.req.make_async_request("GET", url)).json())["adminLogList"]
		return datos

	async def feature(self, days: int = args.FeatureDays.ONE_DAY, userId: str | None = None, chatId: str | None = None, blogId: str | None = None, wikiId: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Feature object (tested live).

		**Parameters**
		- days: feature days
		- userId: user Id
		- blogId: blog Id
		- wikiId: wiki Id
		- quizId: quiz Id
			- can be only one field
		"""
		times: dict[str, Any] = {
			"chatId": {
				1: 3600,
				2: 7200,
				3: 10800
			},
			"ect": {
				1: 86400,
				2: 172800,
				3: 259200,
			}
		}
		tipo = "chatId" if chatId else "ect"
		if days not in times[tipo].keys(): raise exceptions.WrongType(days)

		opcion: dict[str, Any] = {"featuredDuration": times[tipo][days]}
		data = {"adminOpName": 114, "adminOpValue": opcion}

		if userId:
			opcion["featuredType"] = 4
			url = f"/x{comId or self.comId}/s/user-profile/{userId}/admin"
		elif blogId:
			opcion["featuredType"] = 1
			url = f"/x{comId or self.comId}/s/blog/{blogId}/admin"
		elif wikiId:
			opcion["featuredType"] = 1
			url = f"/x{comId or self.comId}/s/item/{wikiId}/admin"
		elif chatId:
			opcion["featuredType"] = 5
			url = f"/x{comId or self.comId}/s/chat/thread/{chatId}/admin"
		else: raise exceptions.SpecifyType

		return await (await self.req.make_async_request("POST", url, data)).json()

	async def unfeature(self, userId: str | None = None, chatId: str | None = None, blogId: str | None = None, wikiId: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Unfeature object (tested live).

		**Parameters**
		- userId: user Id
		- blogId: blog Id
		- wikiId: wiki Id
		- quizId: quiz Id
			- can be only one field
		"""
		data = {
			"adminOpName": 114,
			"adminOpValue": {"featuredType": 0}
		}

		if userId:
			url = f"/x{comId or self.comId}/s/user-profile/{userId}/admin"
		elif blogId:
			url = f"/x{comId or self.comId}/s/blog/{blogId}/admin"
		elif wikiId:
			url = f"/x{comId or self.comId}/s/item/{wikiId}/admin"
		elif chatId:
			url = f"/x{comId or self.comId}/s/chat/thread/{chatId}/admin"
		else: raise exceptions.SpecifyType

		return await (await self.req.make_async_request("POST", url, data)).json()

	async def hide(self, userId: str | None = None, chatId: str | None = None, blogId: str | None = None, wikiId: str | None = None, quizId: str | None = None, fileId: str | None = None, reason: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Hide object (tested live).

		**Parameters**
		- userId: user Id
		- blogId: blog Id
		- wikiId: wiki Id
		- quizId: quiz Id
		- fileId: file Id
			- can be only one field
		- reason: hide reason
		"""
		
		data = {
			"adminOpName": 110,
			"adminOpNote": {
				"content": reason,
			}
		}
		if userId is None:
			data["adminOpValue"] = 9

		if userId:
			data["adminOpName"] = 18
			url = f"/x{comId or self.comId}/s/user-profile/{userId}/admin"
		elif blogId:
			url = f"/x{comId or self.comId}/s/blog/{blogId}/admin"
		elif quizId:
			url = f"/x{comId or self.comId}/s/blog/{quizId}/admin"
		elif wikiId:
			url = f"/x{comId or self.comId}/s/item/{wikiId}/admin"
		elif chatId:
			url = f"/x{comId or self.comId}/s/chat/thread/{chatId}/admin"
		elif fileId:
			url = f"/x{comId or self.comId}/s/shared-folder/files/{fileId}/admin"
		else: raise exceptions.SpecifyType

		return await (await self.req.make_async_request("POST", url, data)).json()

	async def unhide(self, userId: str | None = None, chatId: str | None = None, blogId: str | None = None, wikiId: str | None = None, quizId: str | None = None, fileId: str | None = None, reason: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		unhide object (tested live).

		**Parameters**
		- userId: user Id
		- blogId: blog Id
		- wikiId: wiki Id
		- quizId: quiz Id
		- fileId: file Id
			- can be only one field
		- reason: unhide reason
		"""

		data = {
			"adminOpName": 110,
			"adminOpNote": {
				"content": reason
			}
		}
		if userId is None:
			data["adminOpValue"] = 0

		if userId:
			data["adminOpName"] = 19
			url = f"/x{comId or self.comId}/s/user-profile/{userId}/admin"
		elif blogId:
			url = f"/x{comId or self.comId}/s/blog/{blogId}/admin"
		elif quizId:
			url = f"/x{comId or self.comId}/s/blog/{quizId}/admin"
		elif wikiId:
			url = f"/x{comId or self.comId}/s/item/{wikiId}/admin"
		elif chatId:
			url = f"/x{comId or self.comId}/s/chat/thread/{chatId}/admin"
		elif fileId:
			url = f"/x{comId or self.comId}/s/shared-folder/files/{fileId}/admin"
		else: raise exceptions.SpecifyType

		return await (await self.req.make_async_request("POST", url, data)).json()

	async def edit_titles(self, userId: str, titles: list[dict[str, Any]], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Edit user's titles (tested live).

		**Parameters**
		- userId: user id
		- titles: list of titles

		- example: 
		[
			{"title": "#00FF00"},
			{"cute girl": "#FFC0CB"}
		]

		titles = [{"title name": "title color"}]
		"""

		tlt = list()
		for titulo in titles:
			for title, color in titulo.items():
				tlt.append(
					{"title": title, "color": color}
				)
		data = {
			"adminOpName": 207,
			"adminOpValue": {
				"titles": tlt
			}
		}

		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/user-profile/{userId}/admin", data)).json()

	
	async def warn(self, userId: str, reason: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Give a warn to user.

		Not tested live: it acts on another member.

		**Parameters**
		- userId: user Id
		- reason: warn reason
		"""
		data = {
			"uid": userId,
			"title": "Custom",
			"content": reason,
			"attachedObject": {
				"objectId": userId,
				"objectType": 0
			},
			"penaltyType": 0,
			"adminOpNote": {},
			"noticeType": 7
		}

		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notice", data)).json()


	async def get_strike_templates(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		get strike templates (tested live)
		"""
		return await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/notice/message-template/strike")).json()

	async def get_warn_templates(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		get warn templates (tested live)
		"""
		return await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/notice/message-template/warning")).json()


	async def strike(self, userId: str, time: int = args.StrikeTime.ONE_HOUR, title: str | None = None, reason: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Give a strike (warn + read only mode) to user.

		Not tested live: it acts on another member.

		**Parameters**
		- userId: str
		- title: strike title
		- reason: strike reason
		- time: 
			- time == 1 is 1 hour
			- time == 2 is 3 hours
			- time == 3 is 6 hours
			- time == 4 is 12 hours
			- time == 5 is 24 hours
				- use ``amino.arguments.StrikeTime``
		"""

		times = {
			1: 3600,
			2: 10800,
			3: 21600,
			4: 43200,
			5: 86400
		}
		if time not in times.keys():raise exceptions.WrongType(time)

		data = {
			"uid": userId,
			"title": title,
			"content": reason,
			"attachedObject": {
				"objectId": userId,
				"objectType": 0
			},
			"penaltyType": 1,
			"penaltyValue": times[time],
			"adminOpNote": {},
			"noticeType": 4
		}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/notice", data)).json()

	async def get_reports_page(self, status: str = "pending", size: int = 25, pageToken: str | None = None, comId: str | int | None = None) -> Page[resp.ReportLog]:
		"""
		The reports (flags) of the community, for the staff, with the token of the next page (tested live).

		**Parameters**
		- status : "pending" (still to review) or "handled".
		- size : Size of the page.
		- pageToken : The ``next_page_token`` of the previous page.
		"""
		url = f"/x{comId or self.comId}/s/flag?size={size}&status={status}&type=all&pagingType=t"
		if pageToken: url += f"&pageToken={quote(pageToken, safe='')}"
		data = await (await self.req.make_async_request("GET", url)).json()
		return Page([resp.ReportLog(x) for x in data.get("flagList") or []], (data.get("paging") or {}).get("nextPageToken"))

	async def get_join_requests(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict[str, Any]]:
		"""
		The pending requests to join the community (when it is not open to everyone). Only
		for leaders: a curator gets ActionNotAllowed (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/community/membership-request?status=pending&start={start}&size={size}")).json()
		return list(data.get("communityMembershipRequestList") or [])

	async def get_invite_links(self, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[dict[str, Any]]:
		"""
		The active invitation links of the community. Only for leaders (tested live).

		**Parameters**
		- start : Where to start the list.
		- size : Size of the list.
		"""
		data = await (await self.req.make_async_request("GET", f"/g/s-x{comId or self.comId}/community/invitation?status=normal&start={start}&size={size}")).json()
		return list(data.get("communityInvitationList") or [])

	async def create_invite_link(self, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Create an invitation link to the community; it has ``link``, ``inviteCode`` and the
		``invitationId`` to delete it. Only for leaders (tested live).
		"""
		data = {"duration": 0, "force": True, "timestamp": Generator.reqtime()}
		return (await (await self.req.make_async_request("POST", f"/g/s-x{comId or self.comId}/community/invitation", data)).json()).get("communityInvitation") or {}

	async def delete_invite_link(self, invitationId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Delete an invitation link, so it no longer works. Only for leaders (tested live).

		**Parameters**
		- invitationId : The ``invitationId`` of the link.
		"""
		return await (await self.req.make_async_request("DELETE", f"/g/s-x{comId or self.comId}/community/invitation/{invitationId}")).json()

	async def create_blog_category(self, title: str, content: str = "", icon: str | None = None, comId: str | int | None = None) -> resp.BlogCategory:
		"""
		Create a category for the posts of the community; only leaders (tested live).

		**Parameters**
		- title : Name of the category.
		- content : Description.
		- icon : Link of an image already uploaded.
		"""
		data = {"label": title, "content": content, "icon": icon, "timestamp": int(time() * 1000)}
		return resp.BlogCategory((await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/blog-category", data)).json()).get("blogCategory") or {})

	async def edit_blog_category(self, categoryId: str, title: str | None = None, content: str | None = None, icon: str | None = None, hidden: bool | None = None, comId: str | int | None = None) -> resp.BlogCategory:
		"""
		Change a category of posts; only leaders (tested live).

		**Parameters**
		- categoryId : ID of the category.
		- title : New name.
		- content : New description.
		- icon : Link of a new image.
		- hidden : True to hide it from the members, False to show it again.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if title is not None: data["label"] = title
		if content is not None: data["content"] = content
		if icon is not None: data["icon"] = icon
		if hidden is not None: data["status"] = 9 if hidden else 0
		return resp.BlogCategory((await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/blog-category/{categoryId}", data)).json()).get("blogCategory") or {})

	async def delete_blog_category(self, categoryId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Delete a category of posts; the posts stay, without it. Only leaders (tested live).

		**Parameters**
		- categoryId : ID of the category.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/blog-category/{categoryId}")).json()

	async def reorder_blog_categories(self, categoryIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Put the categories of posts in this order; only leaders (tested live).

		**Parameters**
		- categoryIds : IDs of the categories, in the new order.
		"""
		data = {"blogCategoryIdList": categoryIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/blog-category/position", data)).json()

	async def edit_wiki_category(self, categoryId: str, title: str | None = None, content: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Change the name or the description of a category of the catalog (tested live).

		**Parameters**
		- categoryId : ID of the category.
		- title : New name.
		- content : New description.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if title is not None: data["label"] = title
		if content is not None: data["content"] = content
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/item-category/{categoryId}", data)).json()

	async def delete_wiki_category(self, categoryId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Delete a category of the catalog (tested live).

		**Parameters**
		- categoryId : ID of the category.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/item-category/{categoryId}")).json()

	async def get_wiki_submission(self, requestId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		A request to put a wiki entry in the catalog, by its ID (tested live).

		**Parameters**
		- requestId : ID of the request (``get_wiki_submissions``).
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/knowledge-base-request/{requestId}")).json()).get("knowledgeBaseRequest") or {}

	async def get_report_logs(self, objectId: str, start: int = 0, size: int = 25, comId: str | int | None = None) -> list[resp.ReportLog]:
		"""
		Every report of one thing, for the staff: ``flagType``, ``message``, ``reporter`` and
		``createdTime`` of each one (tested live).

		**Parameters**
		- objectId : ID of the reported thing (the ``objectId`` of ``get_reports_page``).
		- start : Where to start the list.
		- size : Size of the list.
		"""
		url = f"/x{comId or self.comId}/s/flag/target-object/{objectId}/flag-logs?start={start}&size={size}"
		return [resp.ReportLog(x) for x in (await (await self.req.make_async_request("GET", url)).json()).get("flagLogList") or []]

	async def resolve_reports(self, objectId: str, dismiss: bool = False, message: str = "", comId: str | int | None = None) -> dict[str, Any]:
		"""
		Close the pending reports of one thing, for the staff (tested live).

		**Parameters**
		- objectId : ID of the reported thing.
		- dismiss : True to dismiss them (nothing was wrong), False to mark them as resolved.
		- message : A note of the staff.
		"""
		data = {"resolveType": 0 if dismiss else 1, "resolveMessage": message, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/flag/target-object/{objectId}/resolved", data)).json()

	async def admin_action(self, objectType: str, objectId: str, operation: int, value: Any = None, note: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Any moderation action of the staff, by its code; the other functions of moderation
		(``hide``, ``feature``, ``edit_titles``...) use it with the right code (tested live).

		**Parameters**
		- objectType : "user-profile", "blog", "item" (a wiki entry) or "chat/thread".
		- objectId : ID of the thing.
		- operation : Code of the action: 18/19 hide or show a profile, 110 hide (value 9) or
		  show (value 0) a post, 114 feature, 116 unfeature, 103 move a post to the category
		  of value, 207 titles of a profile, 240/241 put or take a quiz in the best quizzes.
		- value : Value of the action, if it needs one.
		- note : Reason saved in the moderation history.
		"""
		data: dict[str, Any] = {"adminOpName": operation, "adminOpNote": {"content": note} if note else {}, "timestamp": int(time() * 1000)}
		if value is not None: data["adminOpValue"] = value
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/{objectType}/{objectId}/admin", data)).json()

	async def move_blog_to_category(self, blogId: str, categoryId: str, note: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Move a post to another category of blogs, for the staff (tested live).

		**Parameters**
		- blogId : ID of the Blog.
		- categoryId : ID of the category (``get_blog_categories``).
		- note : Reason saved in the moderation history.
		"""
		return await self.admin_action("blog", blogId, 103, categoryId, note, comId)

	async def set_best_quiz(self, quizId: str, best: bool = True, note: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Put a quiz in the best quizzes of the community, or take it out; for the staff (tested live).

		**Parameters**
		- quizId : ID of the quiz.
		- best : False to take it out.
		- note : Reason saved in the moderation history.
		"""
		return await self.admin_action("blog", quizId, 240 if best else 241, None, note, comId)

	async def reorder_featured_blogs(self, blogIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Order the featured posts: the first of the list goes first; for the staff (tested live).

		**Parameters**
		- blogIds : IDs of the featured posts, in the new order.
		"""
		data = {"objectIdList": blogIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/feed/featured/reorder", data)).json()

	async def reorder_featured_users(self, userIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Order the featured members: the first of the list goes first; for the staff (tested live).

		**Parameters**
		- userIds : IDs of the featured members (up to 100), in the new order.
		"""
		data = {"uidList": userIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/user-profile/featured/reorder", data)).json()

	async def reorder_catalog_categories(self, categoryIds: list[str], parentCategoryId: str = CATALOG_ROOT, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Order the categories of the catalog inside one category; for the staff (tested live).

		**Parameters**
		- categoryIds : IDs of the categories, in the new order.
		- parentCategoryId : The category they are in; by default, the top of the catalog.
		"""
		data = {"itemCategoryIdList": categoryIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/item-category/{parentCategoryId}/position", data)).json()

	async def reorder_catalog_wikis(self, categoryId: str, wikiIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Order the wiki entries of a category of the catalog; for the staff (tested live).

		**Parameters**
		- categoryId : ID of the category.
		- wikiIds : IDs of its entries, in the new order.
		"""
		data = {"itemIdList": wikiIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/item-category/{categoryId}/item-position", data)).json()

	async def move_catalog_wikis(self, categoryId: str, wikiIds: list[str], destinationCategoryId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Move wiki entries of the catalog from one category to another; for the staff (tested live).

		**Parameters**
		- categoryId : ID of the category they are in.
		- wikiIds : IDs of the entries.
		- destinationCategoryId : ID of the new category.
		"""
		data = {"itemIdList": wikiIds, "destinationCategoryId": destinationCategoryId, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/item-category/{categoryId}/item-move", data)).json()

	async def remove_from_category(self, categoryId: str, wikiIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Take wiki entries out of one category of the catalog; they stay in the catalog and in
		their other categories. For the staff (tested live).

		**Parameters**
		- categoryId : ID of the category.
		- wikiIds : IDs of the entries (up to 100).
		"""
		data = {"itemIdList": wikiIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/item-category/{categoryId}/item-remove", data)).json()

	async def edit_shared_folder(self, folderId: str, title: str | None = None, description: str | None = None, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Change the title or the description of a folder of the shared folder (tested live).

		**Parameters**
		- folderId : ID of the folder.
		- title : New title.
		- description : New description.
		"""
		data: dict[str, Any] = {"timestamp": int(time() * 1000)}
		if title is not None: data["title"] = title
		if description is not None: data["description"] = description
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/shared-folder/folders/{folderId}", data)).json()

	async def delete_shared_folder(self, folderId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Delete a folder of the shared folder; its files stay in the shared folder (tested live).

		**Parameters**
		- folderId : ID of the folder.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/shared-folder/folders/{folderId}")).json()

	async def reorder_shared_folders(self, folderIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		Order the folders of the shared folder; for the staff (tested live).

		**Parameters**
		- folderIds : IDs of the folders, in the new order.
		"""
		data = {"folderIdList": folderIds, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/shared-folder/folders/reorder", data)).json()

	async def grant_fan_club(self, userId: str, monthlyFee: int, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Give a member a fan club, with its monthly fee; only leaders (tested live).

		**Parameters**
		- userId : ID of the User.
		- monthlyFee : Coins a month, from 1 to 500.
		"""
		data = {"monthlyFee": monthlyFee, "timestamp": int(time() * 1000)}
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/influencer/{userId}", data)).json()

	async def revoke_fan_club(self, userId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Take the fan club away from a member; only leaders (tested live).

		**Parameters**
		- userId : ID of the User.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/influencer/{userId}")).json()


	async def approve_join_request(self, requestId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Accept a request to join the community (``get_join_requests``).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- requestId : ``requestId`` of the request.
		"""
		return (await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/community/membership-request/{requestId}/approve")).json()).get("communityMembershipRequest") or {}

	async def reject_join_request(self, requestId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Reject a request to join the community.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- requestId : ``requestId`` of the request.
		"""
		return (await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/community/membership-request/{requestId}/reject")).json()).get("communityMembershipRequest") or {}

	async def get_message_templates(self, comId: str | int | None = None) -> list[dict[str, Any]]:
		"""
		Ready texts for the messages of the staff (``title``, ``content``).

		Not tested live: new route of the server, checked against its source.
		"""
		return (await (await self.req.make_async_request("GET", f"/x{comId or self.comId}/s/admin/message-template")).json()).get("messageTemplateList") or []

	async def cancel_role_invite(self, noticeId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Take back an invitation to be leader, curator or agent that was not answered yet.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- noticeId : ID of the notice of the invitation.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/notice/{noticeId}")).json()

	async def reorder_store_stickers(self, sectionId: str, collectionIds: list[str], comId: str | int | None = None) -> dict[str, Any]:
		"""
		The order of the sticker packs shared in the community store.

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- sectionId : ID of the section of the store.
		- collectionIds : IDs of the packs, in the new order.
		"""
		return await (await self.req.make_async_request("POST", f"/x{comId or self.comId}/s/store/sections/{sectionId}/items/reorder", {"objectIdList": collectionIds})).json()

	async def remove_store_stickers(self, sectionId: str, collectionId: str, comId: str | int | None = None) -> dict[str, Any]:
		"""
		Take a sticker pack out of the community store (its owner keeps it).

		Not tested live: new route of the server, checked against its source.

		**Parameters**
		- sectionId : ID of the section of the store.
		- collectionId : ID of the pack.
		"""
		return await (await self.req.make_async_request("DELETE", f"/x{comId or self.comId}/s/store/sections/{sectionId}/items/target-object/{collectionId}")).json()
