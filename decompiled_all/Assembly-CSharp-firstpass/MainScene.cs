using UnityEngine;

public class MainScene : MonoBehaviour
{
	private string tapPointsLabel = string.Empty;

	private bool autoRefresh;

	private bool openingFullScreenAd;

	private void Start()
	{
		if (Application.platform == RuntimePlatform.Android)
		{
			AndroidJNI.AttachCurrentThread();
		}
		TapjoyPlugin.EnableLogging(enable: true);
		if (Application.platform == RuntimePlatform.Android)
		{
			TapjoyPlugin.RequestTapjoyConnect("bba49f11-b87f-4c0f-9632-21aa810dd6f1", "yiQIURFEeKm0zbOggubu");
		}
		else if (Application.platform == RuntimePlatform.IPhonePlayer)
		{
			TapjoyPlugin.RequestTapjoyConnect("4053b349-ba5d-4699-bcfc-7f530108a9bc", "hpF5c9iPLqoQWwiIgGWx");
		}
		TapjoyPlugin.GetTapPoints();
		TapjoyPlugin.GetDisplayAd();
	}

	private void Awake()
	{
		MonoBehaviour.print("Awaking and adding Tapjoy Events");
		TapjoyPlugin.connectCallSucceeded += HandleTapjoyConnectSuccess;
		TapjoyPlugin.connectCallFailed += HandleTapjoyConnectFailed;
		TapjoyPlugin.getTapPointsSucceeded += HandleGetTapPointsSucceeded;
		TapjoyPlugin.getTapPointsFailed += HandleGetTapPointsFailed;
		TapjoyPlugin.spendTapPointsSucceeded += HandleSpendTapPointsSucceeded;
		TapjoyPlugin.spendTapPointsFailed += HandleSpendTapPointsFailed;
		TapjoyPlugin.awardTapPointsSucceeded += HandleAwardTapPointsSucceeded;
		TapjoyPlugin.awardTapPointsFailed += HandleAwardTapPointsFailed;
		TapjoyPlugin.tapPointsEarned += HandleTapPointsEarned;
		TapjoyPlugin.getFullScreenAdSucceeded += HandleGetFullScreenAdSucceeded;
		TapjoyPlugin.getFullScreenAdFailed += HandleGetFullScreenAdFailed;
		TapjoyPlugin.getDailyRewardAdSucceeded += HandleGetDailyRewardAdSucceeded;
		TapjoyPlugin.getDailyRewardAdFailed += HandleGetDailyRewardAdFailed;
		TapjoyPlugin.getDisplayAdSucceeded += HandleGetDisplayAdSucceeded;
		TapjoyPlugin.getDisplayAdFailed += HandleGetDisplayAdFailed;
		TapjoyPlugin.videoAdStarted += HandleVideoAdStarted;
		TapjoyPlugin.videoAdFailed += HandleVideoAdFailed;
		TapjoyPlugin.videoAdCompleted += HandleVideoAdCompleted;
		TapjoyPlugin.viewOpened += HandleViewOpened;
		TapjoyPlugin.viewClosed += HandleViewClosed;
		TapjoyPlugin.showOffersFailed += HandleShowOffersFailed;
	}

	private void OnDisable()
	{
		MonoBehaviour.print("Disabling and removing Tapjoy Events");
		TapjoyPlugin.connectCallSucceeded -= HandleTapjoyConnectSuccess;
		TapjoyPlugin.connectCallFailed -= HandleTapjoyConnectFailed;
		TapjoyPlugin.getTapPointsSucceeded -= HandleGetTapPointsSucceeded;
		TapjoyPlugin.getTapPointsFailed -= HandleGetTapPointsFailed;
		TapjoyPlugin.spendTapPointsSucceeded -= HandleSpendTapPointsSucceeded;
		TapjoyPlugin.spendTapPointsFailed -= HandleSpendTapPointsFailed;
		TapjoyPlugin.awardTapPointsSucceeded -= HandleAwardTapPointsSucceeded;
		TapjoyPlugin.awardTapPointsFailed -= HandleAwardTapPointsFailed;
		TapjoyPlugin.tapPointsEarned -= HandleTapPointsEarned;
		TapjoyPlugin.getFullScreenAdSucceeded -= HandleGetFullScreenAdSucceeded;
		TapjoyPlugin.getFullScreenAdFailed -= HandleGetFullScreenAdFailed;
		TapjoyPlugin.getDailyRewardAdSucceeded -= HandleGetDailyRewardAdSucceeded;
		TapjoyPlugin.getDailyRewardAdFailed -= HandleGetDailyRewardAdFailed;
		TapjoyPlugin.getDisplayAdSucceeded -= HandleGetDisplayAdSucceeded;
		TapjoyPlugin.getDisplayAdFailed -= HandleGetDisplayAdFailed;
		TapjoyPlugin.videoAdStarted -= HandleVideoAdStarted;
		TapjoyPlugin.videoAdFailed -= HandleVideoAdFailed;
		TapjoyPlugin.videoAdCompleted -= HandleVideoAdCompleted;
		TapjoyPlugin.viewOpened -= HandleViewOpened;
		TapjoyPlugin.viewClosed -= HandleViewClosed;
		TapjoyPlugin.showOffersFailed -= HandleShowOffersFailed;
	}

	public void HandleTapjoyConnectSuccess()
	{
		MonoBehaviour.print("HandleTapjoyConnectSuccess");
	}

	public void HandleTapjoyConnectFailed()
	{
		MonoBehaviour.print("HandleTapjoyConnectFailed");
	}

	private void HandleGetTapPointsSucceeded(int points)
	{
		MonoBehaviour.print("HandleGetTapPointsSucceeded: " + points);
		tapPointsLabel = "Total TapPoints: " + TapjoyPlugin.QueryTapPoints();
	}

	public void HandleGetTapPointsFailed()
	{
		MonoBehaviour.print("HandleGetTapPointsFailed");
	}

	public void HandleSpendTapPointsSucceeded(int points)
	{
		MonoBehaviour.print("HandleSpendTapPointsSucceeded: " + points);
		tapPointsLabel = "Total TapPoints: " + TapjoyPlugin.QueryTapPoints();
	}

	public void HandleSpendTapPointsFailed()
	{
		MonoBehaviour.print("HandleSpendTapPointsFailed");
	}

	public void HandleAwardTapPointsSucceeded()
	{
		MonoBehaviour.print("HandleAwardTapPointsSucceeded");
		tapPointsLabel = "Total TapPoints: " + TapjoyPlugin.QueryTapPoints();
	}

	public void HandleAwardTapPointsFailed()
	{
		MonoBehaviour.print("HandleAwardTapPointsFailed");
	}

	public void HandleTapPointsEarned(int points)
	{
		MonoBehaviour.print("CurrencyEarned: " + points);
		tapPointsLabel = "Currency Earned: " + points;
		TapjoyPlugin.ShowDefaultEarnedCurrencyAlert();
	}

	public void HandleGetFullScreenAdSucceeded()
	{
		MonoBehaviour.print("HandleGetFullScreenAdSucceeded");
		TapjoyPlugin.ShowFullScreenAd();
	}

	public void HandleGetFullScreenAdFailed()
	{
		MonoBehaviour.print("HandleGetFullScreenAdFailed");
	}

	public void HandleGetDailyRewardAdSucceeded()
	{
		MonoBehaviour.print("HandleGetDailyRewardAdSucceeded");
		TapjoyPlugin.ShowDailyRewardAd();
	}

	public void HandleGetDailyRewardAdFailed()
	{
		MonoBehaviour.print("HandleGetDailyRewardAdFailed");
	}

	public void HandleGetDisplayAdSucceeded()
	{
		MonoBehaviour.print("HandleGetDisplayAdSucceeded");
		if (!openingFullScreenAd)
		{
			TapjoyPlugin.ShowDisplayAd();
		}
	}

	public void HandleGetDisplayAdFailed()
	{
		MonoBehaviour.print("HandleGetDisplayAdFailed");
	}

	public void HandleVideoAdStarted()
	{
		MonoBehaviour.print("HandleVideoAdStarted");
	}

	public void HandleVideoAdFailed()
	{
		MonoBehaviour.print("HandleVideoAdFailed");
	}

	public void HandleVideoAdCompleted()
	{
		MonoBehaviour.print("HandleVideoAdCompleted");
	}

	public void HandleViewOpened(TapjoyViewType viewType)
	{
		MonoBehaviour.print("HandleViewOpened of view type " + viewType);
		openingFullScreenAd = true;
	}

	public void HandleViewClosed(TapjoyViewType viewType)
	{
		MonoBehaviour.print("HandleViewClosed of view type " + viewType);
		openingFullScreenAd = false;
	}

	public void HandleShowOffersFailed()
	{
		MonoBehaviour.print("HandleShowOffersFailed");
	}

	public void ResetTapPointsLabel()
	{
		tapPointsLabel = "Updating Tap Points...";
	}

	private void OnGUI()
	{
		if (!openingFullScreenAd)
		{
			GUIStyle gUIStyle = new GUIStyle();
			gUIStyle.alignment = TextAnchor.MiddleCenter;
			gUIStyle.normal.textColor = Color.white;
			gUIStyle.wordWrap = true;
			float num = Screen.width / 2;
			float num2 = 60f;
			float num3 = 300f;
			float height = 50f;
			float num4 = 20f;
			float num5 = 100f;
			if (Input.GetKeyDown(KeyCode.Escape))
			{
				Application.Quit();
			}
			GUI.Label(new Rect(num - 200f, num5, 400f, 25f), "Tapjoy Connect Sample App", gUIStyle);
			num5 += num4 + 10f;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Show Offers"))
			{
				TapjoyPlugin.ShowOffers();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Show Daily Reward Ad"))
			{
				TapjoyPlugin.GetDailyRewardAd();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Get Display Ad"))
			{
				TapjoyPlugin.GetDisplayAd();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Hide Display Ad"))
			{
				TapjoyPlugin.HideDisplayAd();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Toggle Display Ad Auto-Refresh"))
			{
				autoRefresh = !autoRefresh;
				TapjoyPlugin.EnableDisplayAdAutoRefresh(autoRefresh);
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Show FullScreen Ad"))
			{
				TapjoyPlugin.GetFullScreenAd();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Get Tap Points"))
			{
				TapjoyPlugin.GetTapPoints();
				ResetTapPointsLabel();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Spend Tap Points"))
			{
				TapjoyPlugin.SpendTapPoints(10);
				ResetTapPointsLabel();
			}
			num5 += num2;
			if (GUI.Button(new Rect(num - num3 / 2f, num5, num3, height), "Award Tap Points"))
			{
				TapjoyPlugin.AwardTapPoints(10);
				ResetTapPointsLabel();
			}
			num5 += num4;
			GUI.Label(new Rect(num - 200f, num5, 400f, 150f), tapPointsLabel, gUIStyle);
		}
	}
}
