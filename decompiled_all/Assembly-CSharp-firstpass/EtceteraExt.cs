using System;
using UnityEngine;

public class EtceteraExt : MonoBehaviourExt
{
	private static string[] buttons = new string[0];

	private static Action<int> askForReviewAction;

	public void OnEnable()
	{
		EtceteraAndroidManager.askForReviewWillOpenMarketEvent += askForReviewWillOpenMarketEvent;
		EtceteraAndroidManager.askForReviewRemindMeLaterEvent += askForReviewRemindMeLaterEvent;
		EtceteraAndroidManager.askForReviewDontAskAgainEvent += askForReviewDontAskAgainEvent;
	}

	public void OnDisable()
	{
		EtceteraAndroidManager.askForReviewWillOpenMarketEvent -= askForReviewWillOpenMarketEvent;
		EtceteraAndroidManager.askForReviewRemindMeLaterEvent -= askForReviewRemindMeLaterEvent;
		EtceteraAndroidManager.askForReviewDontAskAgainEvent -= askForReviewDontAskAgainEvent;
	}

	private void askForReviewEvent(string text)
	{
		if (text == buttons[0])
		{
			askForReviewWillOpenMarketEvent();
			return;
		}
		if (text == buttons[1])
		{
			askForReviewRemindMeLaterEvent();
		}
		if (text == buttons[2])
		{
			askForReviewDontAskAgainEvent();
		}
	}

	private void askForReviewWillOpenMarketEvent()
	{
		askForReviewAction(1);
	}

	private void askForReviewRemindMeLaterEvent()
	{
		askForReviewAction(2);
	}

	private void askForReviewDontAskAgainEvent()
	{
		askForReviewAction(3);
	}

	public static void askForReview(Action<int> evt)
	{
		askForReviewAction = evt;
		EtceteraAndroid.askForReviewNow(Localization.instance.Get("askForReview.title"), Localization.instance.Get("askForReview.text"));
	}

	public static void ShowIndicator()
	{
		Handheld.SetActivityIndicatorStyle(AndroidActivityIndicatorStyle.Small);
		Handheld.StartActivityIndicator();
	}

	public static void HideIndicator()
	{
		Handheld.StopActivityIndicator();
	}

	public static void inlineWebViewShow(int x, int y, int mx, int my)
	{
	}

	public static void inlineWebViewSetUrl(string page)
	{
		EtceteraAndroid.showCustomWebView(page, disableTitle: false, disableBackButton: false);
	}

	public static void inlineWebViewClose()
	{
		EtceteraAndroid.inlineWebViewClose();
	}

	public static void showMailComposer(string toAddress, string subject, string text, bool isHTML)
	{
		EtceteraAndroid.showEmailComposer(toAddress, subject, text, isHTML);
	}
}
