using System;
using MEService;
using UnityEngine;
using UnityEngine.SocialPlatforms;
using UnityEngine.SocialPlatforms.GameCenter;

public static class GameCenter
{
	public static void init()
	{
	}

	private static void handleEmpty(bool state)
	{
	}

	public static bool isMultiplayerMode()
	{
		return false;
	}

	public static bool isGameCenterAvailable()
	{
		if (Service.instance.internetState != InternetState.Connected)
		{
			return false;
		}
		return false;
	}

	public static string localPlayerName()
	{
		return Social.localUser.userName;
	}

	public static Texture2D localPlayerImage()
	{
		return Social.localUser.image;
	}

	public static void remotePlayer(string userId, Action<Texture2D> callback, Action<string> callbackName)
	{
		Social.LoadUsers(new string[1] { userId }, delegate(IUserProfile[] result)
		{
			callback(result[0].image);
			callbackName(result[0].userName);
		});
	}

	public static bool isPlayerAuthenticated()
	{
		if (Service.instance == null || Service.instance.internetState != InternetState.Connected)
		{
			return false;
		}
		return Social.localUser.authenticated;
	}

	public static void authenticateLocalPlayer(Action<bool> callback)
	{
		Social.localUser.Authenticate(delegate(bool result)
		{
			if (!result)
			{
				NetworkSolutionReference.multiplayerMode = MultiplayerMode.NativeUnity;
				if (Service.instance.internetState == InternetState.Connected)
				{
					ShopMainBridge.ShowNeedGameCenter();
				}
			}
			else
			{
				NetworkSolutionReference.multiplayerMode = MultiplayerMode.GameCenter;
				SysInfo.UpdateAccountID(Social.localUser.id);
			}
			callback(result);
		});
	}

	public static void showAchievements()
	{
		if (isPlayerAuthenticated())
		{
			Social.ShowAchievementsUI();
		}
	}

	public static void resetAchievements()
	{
		GameCenterPlatform.ResetAllAchievements(handleEmpty);
	}

	public static void reportAchievement(string achievementID, float value)
	{
		if (isPlayerAuthenticated())
		{
			Social.ReportProgress(achievementID, value, handleEmpty);
		}
	}

	public static void reportScore(int value, string leaderboardID)
	{
		if (isPlayerAuthenticated())
		{
			Social.ReportScore(value, leaderboardID, handleEmpty);
		}
	}
}
