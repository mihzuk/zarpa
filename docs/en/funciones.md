<a href="README.md"><img src="../imagenes/zarpa.svg" width="48" align="right" alt="zarpa"></a>

<sub>📖 [Documentation](README.md) › Functions</sub>

# Functions

Everything zarpa can ask AltAmino for, by topic. They work the same for the async client (with
`await`) and the sync one (without it). **Client** ones belong to the account (`client.`);
**Community** ones, to a community's client (`sub = client.get_community_client(com_id)` → `sub.`).

The parameter names and what each one returns are in its docstring: your editor shows it while
you type the function. They're also in the [Reference](https://mihzuk.github.io/zarpa/en/referencia/).

| | Topic | |
|:-:|---|---|
| 👤 | [Account](#account-client) | Client |
| 🌐 | [Communities](#communities-client) | Client |
| 💬 | [Global chats](#global-chats-client) | Client |
| 💬 | [Chats](#chats-community) | Community |
| 📝 | [Blogs](#blogs-community) | Community |
| 🧑‍🤝‍🧑 | [Users](#users-community) | Community |
| 🏘️ | [Community](#community-community) | Community |
| 🎭 | [AltAmino app features](#altamino-app-features-community) | Community |
| 🛡️ | [Moderation](#moderation-community-staff) | Community, staff |
| 🏗️ | [Community management](#community-management-community-acm) | Community, ACM |
| 📜 | [Long lists](#long-lists) | |
| ⚡ | [Websocket](#websocket) | |

## Account (Client)

| Function | What it does |
|---|---|
| `login` | Logs in with email and password (or `secret`) and connects the websocket. |
| `login_sid` | Logs in with a SID you already have and its account's ID. |
| `logout` | Logs out. |
| `close` | Closes the websocket and the HTTP connection; call it when the bot stops. |
| `get_account_info` | The account's data. |
| `get_wallet_info` | The account's coins (the wallet is global). |
| `get_coin_history` | The account's coin transactions. |
| `get_global_user_info` | Someone's global profile (outside the communities). |
| `get_global_followers` / `get_global_following` / `get_global_visitors` | Followers, following and visitors of the global profile. |
| `get_global_wall_comments` / `comment_on_global_wall` / `delete_global_wall_comment` | The global profile's wall: read, write or reply and delete. |
| `get_block_list` | Whom the account blocked and who blocked it (global or in the community). |
| `get_global_blocked_users` | Whom the account blocked, with their global profile. |
| `get_global_online_users` | Who is online in all of AltAmino. |
| `get_global_notifications_page` | The global profile's notifications, by pages. |
| `get_account_basic_info` | The account's own basic data (age, birth date, country). |
| `get_push_settings` / `get_affiliations` | The account's push notifications and the IDs of its communities. |
| `change_amino_id` | Change the account's Amino ID (the name in its link). |
| `get_membership` | Whether the account has the paid membership. |
| `follow` / `unfollow` | Follow or unfollow someone (global). |
| `link_telegram` / `unlink_telegram` | Link or unlink a Telegram account (AltAmino). |
| `reset_password_by_support` | Change the password with a support code. |
| `get_recent_visitors` | The new visitors of the profile, one row per community, and the total. |
| `get_birthday` / `set_birthday` | The account's birthday (private). |
| `follow_users` | Follow several people at once (up to 50). |
| `link_community` / `unlink_community` / `reorder_linked_communities` | The communities shown on the global profile: add, remove and reorder. |
| `get_card_color_options` | The colors for the profile card. |
| `get_marriage` / `get_marriage_proposals` / `propose_marriage` / `answer_marriage_proposal` / `divorce` | Marriage: see someone's, the proposals, propose, accept, decline or cancel and divorce. |
| `search_music` / `get_youtube_music` / `set_music_clip` / `report_music` | The profile music: search songs, use a YouTube video, loop only a part and report someone's. |
| `get_youtube_video` | A YouTube video through the server, to play it. |
| `get_plus_features` / `get_plus_access` | Which features are Amino+ and which the account may use. |
| `get_wallet_products` | The coin packs on sale. |
| `account_exists` | Whether there is an account with that e-mail. |

## Communities (Client)

| Function | What it does |
|---|---|
| `get_community_client` | A community's client, by its ID. |
| `get_global_client` | The community client's functions in the global scope (private chats, global blogs...): see [Clients](clientes.md#the-global-client). |
| `search_communities_by_amino_id` | Search communities by their Amino ID (the one in their link); the whole link works too. |
| `get_selected_communities` | The communities the AltAmino team features on the discover screen. |
| `get_supported_languages` | The languages a community can have. |
| `get_announcement` | An AltAmino announcement by its ID. |
| `get_joined_communities` | The account's communities. |
| `get_community_info` | A community's information. |
| `search_communities` / `get_suggested_communities` / `get_trending_communities` | Search communities, the suggested ones and the trending ones. |
| `get_trending_blogs` | The blogs trending in all of AltAmino. |
| `get_announcements` | AltAmino's announcements (app news). |
| `get_live_layers` | How many people are doing each thing right now (global or in the community). |
| `get_global_blogs` / `get_global_community_info` / `get_global_configuration` | AltAmino's global space (community 0): blogs, information and settings. |
| `get_global_blog` / `like_global_blog` / `unlike_global_blog` / `get_global_blog_likes` | A blog in the global space, liking or unliking it and who liked it. |
| `get_global_blog_comments` / `comment_on_global_blog` / `delete_global_blog_comment` | Comments on global blogs: read, write or reply and delete. |
| `tip_global_blog` | Give coins (donate, tip) to a global blog. |
| `get_store_sections` / `get_store_stickers` | The store's sections and its stickers. |
| `get_global_chat_bubbles` / `get_global_avatar_frames` / `get_global_sticker_collections` | The global profile's bubbles, frames and stickers. |
| `get_global_chat_bubble_templates` / `get_chat_bubble_templates` | The templates to make your own bubbles (global or in the community). |
| `get_reminders` | What's pending in each community: unread chats, notifications, whether it already checked in. |
| `get_store_items` | What the AltAmino store sells (frames and bubbles). |
| `resolve_link` | What an AltAmino link points to (blog, chat, profile...). |
| `identify_community` | The community behind a /c/... link, its Amino ID or an invitation (/invite/... or its code, with its `invitationId`), and whether the account is already in or asked to join. |
| `report_global` | Report something in the global space to the AltAmino team. |
| `delete_global_notification` / `clear_global_notifications` | Delete one global notification or all of them. |
| `add_global_bookmark` / `remove_global_bookmark` / `get_global_bookmarks` | The account's global bookmarks. |
| `check_in_all` | Check in to all the account's communities at once, like the AltAmino app's button. |
| `reorder_communities` | Sort the account's communities, like in the app's side list. |
| `buy_global_store_item` | Buy something from the global store (spends coins). |
| `get_membership_products` / `set_membership_auto_renew` | What Amino+ costs and its renewal (Amino+ only). |
| `get_global_sticker_collection` | A sticker collection, with its stickers. |
| `join_community` / `leave_community` | Join or leave a community. |
| `request_join_community` | Ask to join a private community. |
| `get_from_link` | What's behind an AltAmino link (community, user, blog...) and its IDs. |
| `get_from_id` | The link and data of an object from its ID and type. |
| `upload_media` | Upload an image or an audio (bytes or file); returns its link in `mediaValue`. |
| `set_proxy` | Change the proxy (see [Proxies](proxys.md)). |
| `get_popular_communities` / `get_emerging_communities` | Popular communities and new growing ones (by language or category), without the account's. |
| `get_managed_communities` | The communities where the account is leader or agent. |
| `get_highlights` | AltAmino's highlights: the team's picks and the popular ones. |
| `get_spotlight` / `get_discover_chats` / `get_global_stories` | The discover screen: the spotlight, the chats of a module and the global stories. |
| `vote_announcement` / `unvote_announcement` | Like or unlike an announcement of AltAmino. |
| `activate_chat_bubble` / `deactivate_chat_bubble` / `generate_chat_bubble` | Turn one of your chat bubbles on or off, or make one from a template. |

## Global chats (Client)

The chats outside the communities (the ones on the global home).

| Function | What it does |
|---|---|
| `get_my_chats` | The account's chats. |
| `get_recent_chats` | The account's chats in every community at once (also the ones it was invited to). |
| `get_chat_invitations` | The chats the account was invited to and hasn't joined yet, in every community. |
| `get_chat` / `get_chat_users` | A chat and its members. |
| `join_chat` / `leave_chat` | Join or leave. |
| `send_message` / `send_sticker` / `send_media` | Send text (with `extensions` and `diceLanguage`), a sticker or a file. |
| `roll_dice` / `flip_coin` | Roll a die or flip a coin using the server generator. |
| `thank_chat_tipper` | Thank someone who gave coins to a global chat (host only). |
| `get_reaction_users` / `set_chat_tipping` / `claim_chat_host` / `ring_to_call` / `can_invite_to_chat` / `get_view_once_state` / `get_chat_category` | The same as in a community (see Chats), in global chats. |

## Chats (Community)

| Function | What it does |
|---|---|
| `send_message` | Send a text, with a reply (`replyId`), mentions (`mentionUserIds`), `extensions` and `diceLanguage`. |
| `send_image` | An image (bytes) with a text in the same message, `spoiler`, `album` and `extensions`. |
| `roll_dice` / `flip_coin` | Roll a die or flip a coin using the server generator (`/d{n}`, `/coin`). |
| `send_voice` | A voice note (AAC in bytes). |
| `send_sticker` / `send_media` | A sticker or an open file. |
| `get_chat_messages` | A chat's latest messages (deleted ones come with another type and no text). |
| `get_chat_messages_page` | A page of messages with the next one's token, to go through the history. |
| `delete_message` | Delete a message: yours, or anyone's with `asStaff=True` and a reason. |
| `get_message` | A chat message by its ID. |
| `edit_message` | Change the text of one of your messages; it shows as edited (text only, 5 per second). |
| `mark_as_read` | Mark a chat as read up to a message. |
| `get_featured_live_chats` | The chats the staff featured in the community's top bar. |
| `get_reactions` / `add_reaction` / `remove_reaction` | See, add (or change, with `replace=True`) and remove emoji or sticker reactions. The app doesn't show them yet, but they exist. |
| `get_my_chats` / `get_chat` / `get_chat_users` | The account's chats, a specific one and its members. |
| `get_chat_invitations` | The community's chats the account was invited to and hasn't joined yet. Accept with `join_chat`, turn down with `leave_chat`. |
| `get_public_chats` | The community's public chats, also the ones you're not in. |
| `search_my_chats` / `search_public_chats` | Search by title among your chats or the community's public ones. |
| `get_active_public_chats` | The public chats where people are talking right now. |
| `mute_chat` / `pin_chat` | Mute a chat for the account and pin it at the top of the list (or undo it). |
| `start_chat` | Start a chat with someone (private by default). |
| `join_chat` / `leave_chat` / `delete_chat` | Join, leave or delete a chat. |
| `kick` | Kick someone out of a chat (as host). |
| `set_view_only` | Turn view-only mode on or off. |
| `invite_to_chat` | Invite someone to a chat. |
| `edit_chat` | Change a chat's name, description, icon or announcement (pinned or not). |
| `set_chat_background` | Change a chat's background. |
| `apply_chat_bubble` | Use one of your bubbles in a chat. |
| `add_co_hosts` / `delete_co_host` | Add or remove co-hosts. |
| `get_co_hosts` | A chat's co-hosts (only the host sees them). |
| `set_members_can_invite` | Let members invite others, or not. |
| `get_chat_tips` | The coins a chat has received. |
| `tip_chat` / `get_chat_tippers` / `thank_chat_tipper` | Give coins (donate, tip) to a chat (they go to the host, 1 to 500), see who gave them and thank them. |
| `get_chat_reputation` | The reputation earned in a chat's calls. |
| `transfer_host` / `accept_host` | Hand the chat over to someone else or accept it being handed to you. |
| `get_reaction_users` | Who reacted to a message (or with one reaction). |
| `set_chat_tipping` | Allow coin tips in a chat or not (host or co-host). |
| `claim_chat_host` | Take a chat whose host is gone. |
| `ring_to_call` | Call a chat member into the call going on. |
| `can_invite_to_chat` | Whether someone can be invited to a chat (no blocks, invitations open). |
| `get_view_once_state` | Whether a view-once message was opened or expired. |
| `get_chat_category` | The public chats of a category of the explore screen. |

## Blogs (Community)

| Function | What it does |
|---|---|
| `post_blog` | Post a blog, with images on top (`images=[links]`). |
| `edit_blog` | Change a blog's title and text. |
| `delete_blog` / `delete_wiki` | Delete a blog or a wiki. |
| `get_blog_info` | A blog by its ID. |
| `get_recent_blogs` / `get_featured_blogs` | The latest posts and the featured ones. |
| `get_more_featured_blogs` | The blogs in the featured categories. |
| `get_wiki_categories` | The categories of the wiki catalog. |
| `get_blog_comments` / `get_comment_replies` | A blog's comments and the replies to one. |
| `edit_blog_comment` / `get_comment_likes` | Edit one of your comments on a blog and see who liked it. |
| `search_blogs` | Search the community's blogs by text. |
| `get_hidden_blogs` | The blogs the staff hid (staff only). |
| `get_category_blogs` | The blogs in a category. |
| `get_blog_likes` / `get_wiki_likes` | Who liked a blog or a wiki. |
| `get_stories` | The community's stories. |
| `get_blog_categories` | The community's blog categories. |
| `get_wikis` / `get_user_wikis` / `get_wiki_info` / `get_wiki_comments` | The catalog's wikis, someone's wikis, one wiki and its comments. |
| `get_recent_blogs_page` | A page of the latest posts, with the next one's token. |
| `get_user_blogs` | A person's posts. |
| `like_blog` / `unlike_blog` | Like or unlike. |
| `comment_on_blog` / `delete_blog_comment` | Comment on a blog (or reply to a comment) and delete comments. |
| `like_comment` / `unlike_comment` | Like or unlike a comment on a blog. |
| `comment_on_wiki` / `delete_wiki_comment` | Comment on a wiki (or reply, with `replyTo`) and delete comments. |
| `get_wiki_comment_replies` / `edit_wiki_comment` | The replies to a comment on a wiki (`comment_on_wiki` replies with `replyTo`) and edit one of yours. |
| `like_wiki_comment` / `unlike_wiki_comment` / `get_wiki_comment_likes` | Likes on a wiki's comments and who gave them. |
| `create_wiki` / `edit_wiki` | Post a wiki (with its little data table `props`) and change its title or text. |
| `get_wiki_contributors` / `set_wiki_contributors` | Who made a wiki and choosing whom to credit. |
| `save_wiki` / `unsave_wiki` / `fork_wiki` | Save a catalog wiki to your profile, remove it, or make your own copy. |
| `get_catalog_category` / `get_catalog_wikis` / `get_catalog_previews` | A catalog category with its subcategories and entries, its entries, and the first ones of several at once. With a user's ID, their saved wikis. |
| `like_wiki` / `unlike_wiki` | Like or unlike a wiki. |
| `create_poll` / `vote_poll` | Post a poll and vote in one. |
| `add_poll_option` / `get_my_poll_votes` | Add an answer to a poll (the account votes it) and which ones the account voted in. |
| `create_quiz` / `answer_quiz` | Post a quiz (questions, answers and the right one) and answer one: returns the score. |
| `get_quiz_ranking` / `get_best_quizzes` / `get_trending_quizzes` | A quiz's ranking, the best ones picked by the staff and the most played. |
| `tip_blog` / `get_blog_tippers` / `thank_blog_tipper` | Give coins (donate, tip) to a blog, see who gave it some and thank them. |
| `tip_wiki` / `get_wiki_tippers` / `thank_wiki_tipper` | Give coins (donate, tip) to a wiki, see who gave it some and thank them. |
| `get_blog_reactions` / `add_blog_reaction` / `remove_blog_reaction` | Emoji or sticker reactions on a blog (the app doesn't show them yet). |
| `add_bookmark` / `remove_bookmark` / `get_bookmarks` | Save blogs and wikis in the account's bookmarks, remove them and list them. |
| `set_blog_categories` | Choose a blog's categories (the author or the staff). |
| `get_next_quiz` | Another quiz of the community to play next. |
| `get_blog_feed` / `get_following_blogs` | The latest posts of the community, or only of who you follow. |
| `vote_story_poll` | Vote in the poll of a scene of a story. |

## Users (Community)

| Function | What it does |
|---|---|
| `get_user_info` | Someone's profile in the community. |
| `get_all_users` / `search_users` | The members, or search by name. |
| `get_online_users` | Who is online now. |
| `get_live_layer_users` | Who is doing something now (online, chatting, reading blogs). |
| `get_banned_users` | The banned members. |
| `get_chatting_users` | Who is chatting now. |
| `get_featured_users` | The featured members. |
| `get_visitors` | Who visited the account's profile. |
| `get_blocked_users` | Whom the account blocked. |
| `get_user_followers` / `get_user_following` | Someone's followers and whom they follow. |
| `follow` / `unfollow` | Follow or unfollow. |
| `block` / `unblock` | Block or unblock. |
| `get_wall_comments` / `comment_on_wall` | Read or write on a profile's wall. |
| `delete_wall_comment` | Delete a wall comment. |
| `get_wall_comment_replies` / `edit_wall_comment` | The replies to a wall comment and edit one of yours. |
| `like_wall_comment` / `unlike_wall_comment` / `get_wall_comment_likes` | Likes on wall comments and who gave them. |
| `edit_bio` | Change the account's bio in the community. |
| `edit_profile` | Change the profile's name, picture, bio, background (color and image) and gallery. |
| `set_online_status` | The profile's "online" switch. |
| `get_achievements` | A profile's achievements: posts, followers and time in the community. |

## Community (Community)

| Function | What it does |
|---|---|
| `check_in` / `play_lottery` | The daily check-in and its lottery (with the global client, the daily reward). |
| `get_leaderboard` | The ranking (day, week, reputation...). |
| `get_live_layer_detail` | Detailed live-layer list by kind (`pages`, `blogs`, `quizzes`, `polls`, `commenting-blogs`, `voting-blogs`, `public-chats`, `public-live-chats`, `public-vv-chats`, `public-watching-videos`). |
| `get_notices` / `accept_notice` | The staff's notices for the account and accepting them (for example, becoming a curator). |
| `get_notifications_page` | The account's notifications (likes, comments, followers...), by pages. |
| `mark_notifications_read` | Mark all notifications as read. |
| `delete_notification` / `clear_notifications` | Delete one notification or all of them. |
| `report` | Report something to the staff (a profile, blog, wiki, comment, message, chat or file). |
| `get_official_guidelines` | AltAmino's rules for every community. |
| `get_my_status` | How the account stands in the community: today's check-in, streak, lottery and, for staff, what's pending. |
| `get_check_in_stats` / `get_check_in_history` | A member's check-in streak and the account's history. |
| `repair_check_in` | Recover the last day without a check-in so the streak isn't lost (costs coins). |
| `get_quick_access` / `add_to_quick_access` / `remove_from_quick_access` / `reorder_quick_access` | The account's favorite members (quick access). |
| `apply_avatar_frame` | Put on one of your frames in the community. |
| `get_avatar_frames` / `get_chat_bubbles` / `get_sticker_collections` | The frames, bubbles and stickers the account has. |
| `get_community_stats` | The community's numbers (members, active ones, posts...). |
| `get_share_link` | The link to share a blog, a wiki, a chat or a profile, like the app's button. |
| `get_staff_stats` | The staff's activity in the last 7 days (staff only). |
| `get_guidelines` | The community's rules, the ones in the app. |
| `get_community_configuration` | The community's settings (look, modules, pages). |
| `get_shared_files` | The latest in the shared folder. |
| `get_shared_folders` / `get_shared_folder_stats` | The folders of the shared folder and how many files it has. |
| `get_chat_bubble` / `get_avatar_frame` | The details of a bubble or a frame. |
| `get_community_stickers` | The stickers shared by the community. |
| `get_community_store_items` / `get_community_store_sections` | The store inside the community. |
| `upload_media` | Same as in the client: upload an image or an audio. |
| `upload_shared_files` / `get_shared_file` / `get_user_shared_files` | Upload images to the shared folder and see one file or someone's files. |
| `rename_shared_file` / `delete_shared_files` | Rename or delete your own files (or anyone's, for the staff). |
| `like_shared_file` / `unlike_shared_file` / `get_shared_file_likes` | Likes on the files and who gave them. |
| `get_shared_file_comments` / `comment_on_shared_file` / `delete_shared_file_comment` | A file's comments. |
| `get_shared_folder` / `get_folder_files` / `get_file_folders` | A folder, its files and which folders a file is in. |
| `add_files_to_folder` | Put files into a folder or take them out. |
| `get_sticker_collection` / `get_my_sticker_collections` | A sticker collection and the ones the account made. |
| `create_sticker_collection` / `edit_sticker_collection` / `delete_sticker_collection` | Create, change and delete your own sticker collections. |
| `activate_sticker_collection` | Use a collection in chats, or stop using it. |
| `add_sticker` / `delete_stickers` | Add and delete stickers in your own collection. |
| `save_sticker` | Save someone else's sticker to your personal collection (Amino+ only). |
| `get_fan_club` / `get_fan_club_fans` / `get_my_fan_clubs` | Someone's fan club, its fans and the account's clubs. |
| `subscribe_fan_club` / `set_fan_club_auto_renew` / `unsubscribe_fan_club` | Become a fan (costs coins), the renewal and unsubscribing. |
| `configure_my_fan_club` | Open or close your own club and change its price. |
| `buy_store_item` / `get_recommended_store_items` | Buy in the community store (spends coins) and items similar to one. |

## AltAmino app features (Community)

> [!NOTE]
> Functions the AltAmino app added that aren't in its server's published code. In the global
> client (`get_global_client`) they go to the global profile.

| Function | What it does |
|---|---|
| `get_cosmetics` | The account's cosmetics: name color, profile effect and the effects catalog. |
| `set_name_color` | Change the name's color (one, or two for a gradient); `None` removes it. |
| `set_profile_effect` / `buy_profile_effect` | Put on or take off a profile effect and buy the store's ones (spends coins). |
| `get_title_colors` / `set_title_color` | The name color of whoever has a title (staff). |
| `get_profile_badges` / `select_profile_badge` | The account's badges and which one shows on the profile (global). |
| `get_personas` / `get_persona` | The account's chat (roleplay) characters (up to 20). |
| `create_persona` / `edit_persona` / `delete_persona` | Create, change and delete a character: name, description, sheet, picture and wiki. |
| `send_message_as_persona` | Speak as a character, in private chats or with RPG mode. |
| `set_rpg_mode` | Turn a chat's RPG mode on or off (its host). |
| `get_profile_note` / `set_profile_note` | The profile's note (like a status), with a golden border and hours until it's deleted. |
| `get_profile_music` | A profile's song (AltAmino doesn't let you choose it yet). |
| `send_view_once` | Send an image or a video that opens only once (only in one-on-one chats). |
| `open_view_once` / `preview_view_once` | Open one you received (once) or see your own without using it up. |
| `get_cosmetic_roles` / `create_cosmetic_role` / `edit_cosmetic_role` / `delete_cosmetic_role` | The staff's cosmetic roles: they only change the name's color, they give no powers. |
| `set_member_cosmetic_roles` | Give a member their cosmetic roles (up to 5). |

Cosmetic roles are already in the app, but today the server answers `UnsupportedService` ("It
will be implemented later"): zarpa has them ready for when AltAmino turns them on.

## Moderation (Community, staff)

| Function | What it does |
|---|---|
| `warn` / `strike` | A warning, or a warning with a mute (strike). |
| `get_warn_templates` / `get_strike_templates` | The predefined reasons. |
| `ban_user` / `unban_user` | Ban or unban. |
| `hide` / `unhide` | Hide or show a profile, blog, wiki or chat. |
| `feature` / `unfeature` | Feature or unfeature. |
| `edit_titles` | A profile's titles. |
| `moderation_history` | The moderation history of something. |
| `get_reports_page` | The community's reports (pending or reviewed), by pages. |
| `get_join_requests` | The pending requests to join the community (leaders only). |
| `get_invite_links` / `create_invite_link` / `delete_invite_link` | See, create and delete the community's invite links (leaders only). |
| `get_wiki_submissions` / `accept_wiki_request` / `reject_wiki_request` | The pending wikis. |
| `submit_to_wiki` | Send a wiki for review. |
| `create_wiki_category` / `create_shared_folder` | Wiki categories and shared folders. |
| `edit_wiki_category` / `delete_wiki_category` | Change or delete a catalog category. |
| `get_wiki_submission` | A request to enter the catalog, by its ID. |
| `remove_from_catalog` | Take entries out of the catalog (the author's original wiki stays). |
| `create_blog_category` / `edit_blog_category` / `delete_blog_category` | Create, change (or hide) and delete blog categories (leaders only). |
| `reorder_blog_categories` | Sort the blog categories (leaders only). |
| `get_report_logs` / `resolve_reports` | All the reports about something and closing them (resolved or dismissed). |
| `admin_action` | Any moderation action by its code (`hide`, `feature`... use it). |
| `move_blog_to_category` | Move a blog to another category. |
| `set_best_quiz` | Add or remove a quiz from the best ones. |
| `reorder_featured_blogs` / `reorder_featured_users` | Sort the featured blogs and members. |
| `reorder_catalog_categories` / `reorder_catalog_wikis` | Sort the catalog's categories and a category's entries. |
| `move_catalog_wikis` / `remove_from_category` | Move catalog entries to another category or take them out of one. |
| `edit_shared_folder` / `delete_shared_folder` / `reorder_shared_folders` | Change, delete and sort the folders of the shared folder. |
| `grant_fan_club` / `revoke_fan_club` | Give or take away a member's fan club (leaders only). |
| `approve_join_request` / `reject_join_request` | Accept or reject a request to join. |
| `get_message_templates` | Ready texts for staff messages. |
| `cancel_role_invite` | Take back an unanswered invitation to be leader, curator or agent. |
| `reorder_store_stickers` / `remove_store_stickers` | Reorder or remove the sticker packs of the community store. |

## Community management (Community, ACM)

| Function | What it does |
|---|---|
| `create_community` / `edit_community` / `delete_community` | Create, change or delete a community. |
| `promote_user` / `unpromote_user` | Give or take away a staff rank. |
| `get_moderated_communities` | The communities where the account is a leader or agent. |
| `get_acm_banned_users` | The banned members, as the ACM shows them (leaders and agents). |
| `get_theme_pack` | The community's theme (image, revision and color). |
| `upload_theme_pack` | Uploads a theme pack (the app's zip) and gives its link, for `edit_community` (leaders). |
| `get_modules_schema` / `edit_modules` | The community's modules (blogs, chats, catalog...) and turning them on, off or adjusting them. |
| `edit_navigation` | The side menu and the home tabs. |
| `add_page` / `remove_page` | Your own pages for the menu (a link to a blog, a chat, a website...). |
| `get_min_info` | The community with only its basic data. |
| `get_main_topics` / `set_main_topics` / `suggest_topics` | The main categories of the community and suggested tags. |
| `edit_settings` | Change the settings as the ACM app does: name, icon, description, join type... |
| `get_external_sources` / `get_external_source` / `add_external_source` / `remove_external_source` | External sources (YouTube, Reddit, RSS) whose news are posted in the community. |
| `remove_kindred_community` / `reorder_kindred_communities` | Remove or reorder the friend communities (the leaders' choice). |
| `get_review_requests` / `request_review` / `get_listing_alert` | Ask for the community to be listed again, and see the requests. |
| `check_push` / `get_push_tasks` / `get_push_task` / `send_push` / `cancel_push` | Push notices to the members' phones: check, list, send and cancel. |

## Long lists

List functions give one page (25 by default). To go through a whole list, use `paginate`: it
works with the ones that have `start` and `size` (members, chats, ranking, searches...) and with
the `*_page` ones, which bring the next page's token.

```python
from zarpa import paginate

async for user in paginate(sub.get_all_users, size=100, limit=500):
    print(user.nickname)

#a chat's whole history, with half a second's pause between pages
async for message in paginate(sub.get_chat_messages_page, chat_id, size=100, delay=0.5):
    print(message.content)
```

- `limit`: how many items at most (without it, all of them).
- `delay`: seconds of pause between pages, so as not to flood AltAmino.

With the sync client, `paginate_sync` and a normal `for`.

## Websocket

The real-time actions are sent through the websocket with the account client (`client.`), with
the ID of the chat and of the community. What the server answers is listened to as an event: see
[Events and commands](eventos.md#real-time-actions).

| Function | What it does |
|---|---|
| `online` | Appear online (connected) in the community. |
| `typing` / `stop_typing` | Show "typing..." in a chat, or stop showing it. |
| `recording` / `stop_recording` | Show "recording audio..." in a chat, or stop showing it. |
| `browsing_blogs` | Appear in the list of who is viewing a blog or a quiz. |
| `browsing_leader_boards` | Appear in the list of who is viewing the leaderboard. |
| `open_chat` / `close_chat` | Tell AltAmino the account has a chat open on screen, or closed it. |
| `mark_chat_read` | Mark a chat as read without going through the API. |
| `join_live_chat` / `leave_live_chat` | Join the live room of a chat (voice call, video or screening room), as presenter or viewer, and leave it. |
| `get_live_users` | Who is in the live room of a chat. |
| `fetch_live_channel` | Ask for the audio and video channel of the room (it arrives as `live_channel`). |
| `start_screening_room` | Open a screening room in a chat and become its presenter. |
| `set_screening_playlist` / `get_screening_playlist` | Set or ask for the video playlist of the screening room (YouTube). |
| `request_to_speak` | Ask to speak (raise the hand) in a room. |
| `approve_speaker` / `reject_speaker` | Let someone of the queue speak, or take them out of it (or take back your own request). |
| `clear_speak_requests` | Empty the queue of people asking to speak. |
| `remove_presenter` | Take the presentation away from someone (they become a viewer). |
| `create_socket_event` / `ws_send` / `call` | Send a raw message through the websocket, for what has no function. |

---

<div align="center">

[← Events and commands](eventos.md) · [Index](README.md) · [Errors →](errores.md)

</div>
