using System;
using System.Collections;
using System.Collections.Generic;
namespace MEService
{
	public static class InstanceExtension
	{
		public static Bot bot;

		private static Action<WWW.ResponseState, Bot> getBotCallback;

		public static void getBot(this Instance instance, Action<WWW.ResponseState, Bot> callback, int level)
		{
			getBotCallback = callback;
			Dictionary<string, string> dictionary = new Dictionary<string, string>();
			dictionary.Add("method", "bots");
			dictionary.Add("level", level.ToString());
			WWW wWW = new WWW(WWW.Method.Extention, dictionary, instance._onGetBot);
			instance.StartCoroutine(wWW.Wait());
		}

		private static void _onGetBot(this Instance instance, WWW.ResponseState state, IDictionary json)
		{
			Bot arg = default(Bot);
			if (state == WWW.ResponseState.Success)
			{
				arg.id = uint.Parse(json["id"].ToString());
				arg.name = json["name"].ToString();
				arg.level = uint.Parse(json["level"].ToString());
				arg.wins = uint.Parse(json["wins"].ToString());
				arg.defeats = uint.Parse(json["defeats"].ToString());
				arg.bonusk = float.Parse(json["bonusk"].ToString());
			}
			bot = arg;
			getBotCallback(state, arg);
		}

		public static void updateWin(this Instance instance, uint botid, uint userid, bool botwon, bool userwon, bool gameEnds)
		{
			Dictionary<string, string> dictionary = new Dictionary<string, string>();
			dictionary.Add("method", "winupdate");
			dictionary.Add("hash", Misc.GenerateHash(botid + ";" + userid));
			dictionary.Add("bid", botid.ToString());
			dictionary.Add("uid", userid.ToString());
			dictionary.Add("uw", (!userwon) ? "0" : "1");
			dictionary.Add("bw", (!botwon) ? "0" : "1");
			dictionary.Add("gameends", (!gameEnds) ? "0" : "1");
			WWW wWW = new WWW(WWW.Method.Extention, dictionary, null);
			instance.StartCoroutine(wWW.Wait());
		}
	}
}
